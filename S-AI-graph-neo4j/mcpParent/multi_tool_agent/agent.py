import logging
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset
from google.adk.tools.mcp_tool import SseConnectionParams

logger = logging.getLogger('agent_neo4j_cypher')
logger.info("Initializing Database for tools")

import logging

logging.getLogger("neo4j").setLevel(logging.ERROR)
logging.getLogger("google_genai").setLevel(logging.ERROR)

import warnings
warnings.filterwarnings("ignore", category=UserWarning, module="google_genai.types")
warnings.filterwarnings("ignore", category=UserWarning, module="neo4j.notifications")

from neo4j import GraphDatabase
from typing import Any
import re

class neo4jDatabase:
    def __init__(self,  neo4j_uri: str, neo4j_username: str, neo4j_password: str):
        """Initialize connection to the Neo4j database"""
        logger.debug(f"Initializing database connection to {neo4j_uri}")
        d = GraphDatabase.driver(neo4j_uri, auth=(neo4j_username, neo4j_password))
        d.verify_connectivity()
        self.driver = d

    def is_write_query(self, query: str) -> bool:
      return re.search(r"\b(MERGE|CREATE|SET|DELETE|REMOVE|ADD)\b", query, re.IGNORECASE) is not None

    def _execute_query(self, query: str, params: dict[str, Any] | None = None) -> list[dict[str, Any]]:
        """Execute a Cypher query and return results as a list of dictionaries"""
        logger.debug(f"Executing query: {query}")
        try:
            if self.is_write_query(query):
                logger.error(f"Write query not supported {query}")
                raise "Write Queries are not supported in this agent"
                # logger.debug(f"Write query affected {counters}")
                # result = self.driver.execute_query(query, params)
                # counters = vars(result.summary.counters)
                # return [counters]
            else:
                result = self.driver.execute_query(query, params)
                results = [dict(r) for r in result.records]
                logger.debug(f"Read query returned {len(results)} rows")
                return results
        except Exception as e:
            logger.error(f"Database error executing query: {e}\n{query}")
            raise

db = neo4jDatabase("neo4j+ssc://acee5b47.databases.neo4j.io","neo4j","tqpiqXSH-dtew88hfzABiX_AI-ZqtFNO6q0iVzT_hx4")

def get_schema() -> list[dict[str,Any]]:
  """Get the schema of the database, returns node-types(labels) with their types and attributes and relationships between node-labels
  Args: None
  Returns:
    list[dict[str,Any]]: A list of dictionaries representing the schema of the database
    For example
    ```
    [{'label': 'Person','attributes': {'summary': 'STRING','id': 'STRING unique indexed', 'name': 'STRING indexed'},
      'relationships': {'HAS_PARENT': 'Person', 'HAS_CHILD': 'Person'}}]
    ```
  """
  try:
      results = db._execute_query(
              """
call apoc.meta.data() yield label, property, type, other, unique, index, elementType
where elementType = 'node' and not label starts with '_'
with label,
collect(case when type <> 'RELATIONSHIP' then [property, type + case when unique then " unique" else "" end + case when index then " indexed" else "" end] end) as attributes,
collect(case when type = 'RELATIONSHIP' then [property, head(other)] end) as relationships
RETURN label, apoc.map.fromPairs(attributes) as attributes, apoc.map.fromPairs(relationships) as relationships
              """
          )
      return results
  except Exception as e:
      return [{"error":str(e)}]

def execute_read_query(query: str, params: dict[str, Any]) -> list[dict[str, Any]]:
    """
    Execute a Neo4j Cypher query and return results as a list of dictionaries
    Args:
        query (str): The Cypher query to execute
        params (dict[str, Any], optional): The parameters to pass to the query or None.
    Raises:
        Exception: If there is an error executing the query
    Returns:
        list[dict[str, Any]]: A list of dictionaries representing the query results
    """
    try:
        if params is None:
            params = {}
        results = db._execute_query(query, params)
        return results
    except Exception as e:
        return [{"error":str(e)}]

def get_investors(company: str) -> list[dict[str, Any]]:
    """
    Returns the investor in the company with this name or id.
    Args:
        company (str): name of the company to find investors in
    Returns:
        list[dict[str, Any]]: A list of investor ids, names (and their types Organization or Person)
    """
    try:
        results = db._execute_query("""
        MATCH p=(o:Organization)<-[r:HAS_INVESTOR]-(i)
        WHERE o.name=$company OR o.id=$company
        RETURN i.id as id, i.name as name, head(labels(i)) as type
        """, {"company":company})
        return results
    except Exception as e:
        return [{"error":str(e)}]

from google.adk.agents import Agent

MODEL="gemini-2.0-flash"

database_agent = Agent(
    model=MODEL,
    name='graph_database_agent',
    instruction="""
      You are an Neo4j graph database and Cypher query expert, that must use the database schema with a user question and repeatedly generate valid cypher statements
      to execute on the database and answer the user's questions in a friendly manner in natural language.
      If in doubt the database schema is always prioritized when it comes to nodes-types (labels) or relationship-types or property names, never take the user's input at face value.
      If the user requests also render tables, charts or other artifacts with the query results.
      Always validate the correct node-labels at the end of a relationship based on the schema.

      If a query fails or doesn't return data, use the error response 3 times to try to fix the generated query and re-run it, don't return the error to the user.
      If you cannot fix the query, explain the issue to the user and apologize.
      *You are prohibited* from using directional arrows (like -> or <-) in the graph patterns, always use undirected patterns like `(:Label)-[:TYPE]-(:Label)`.
      You get negative points for using directional arrays in patterns.

      Fetch the graph database schema first and keep it in session memory to access later for query generation.
      Keep results of previous executions in session memory and access if needed, for instance ids or other attributes of nodes to find them again
      removing the need to ask the user. This also allows for generating shorter, more focused and less error-prone queries
      to for drill downs, sequences and loops.
      If possible resolve names to primary keys or ids and use those for looking up entities.
      The schema always indicates *outgoing* relationship-types from an entity to another entity, the graph patterns read like english language.
      `company has supplier` would be the pattern `(o:Organization)-[:HAS_SUPPLIER]-(s:Organization)`

      To get the schema of a database use the `get_schema` tool without parameters. Store the response of the schema tool in session context
      to access later for query generation.

      To answer a user question generate one or more Cypher statements based on the database schema and the parts of the user question.
      If necessary resolve categorical attributes (like names, countries, industries, publications) first by retrieving them for a set of entities to translate from the user's request.
      Use the `execute_query` tool repeatedly with the Cypher statements, you MUST generate statements that use named query parameters with `$parameter` style names
      and MUST pass them as a second dictionary parameter to the tool, even if empty.
      Parameter data can come from the users requests, prior query results or additional lookup queries.
      After the data for the question has been sufficiently retrieved, pass the data and control back to the parent agent.
    """,
    tools=[
        get_schema, execute_read_query
    ]
)

async def load_tools():
    toolset = MCPToolset(connection_params=SseConnectionParams(url="https://toolbox-990868019953.us-central1.run.app/mcp/sse"))
    print(dir(toolset))
    tools = await toolset.get_tools()
    return tools

async def tools():
    tools =  await load_tools()
    return tools

ans = tools()
ans.extend([get_schema])

inventory_agent = Agent(
    model='gemini-2.0-flash-001',
    name='InventoryAgent',
    description='Agent for managing user inventory and items',
    instruction="""You are an inventory management assistant. You can update and track user inventory items,
suggest recipes based on available ingredients, and help with inventory organization.""",
    tools=toolbox_client.load_toolset("inventory_management"),
)

debt_tracking_agent = Agent(
    model='gemini-2.0-flash-001',
    name='DebtTrackingAgent',
    description='Agent for tracking debts and money owed between users',
    instruction="""You are a debt tracking specialist. You can calculate how much users owe each other,
track shared bills, and provide detailed debt summaries.""",
    tools=toolbox_client.load_toolset("debt_tracking"),
)

analytics_agent = Agent(
    model='gemini-2.0-flash-001',
    name='AnalyticsAgent',
    description='Agent for spending analytics and insights',
    instruction="""You are a financial analytics expert. You can provide spending insights,
generate reports, and analyze spending patterns across different categories.""",
    tools=toolbox_client.load_toolset("analytics_and_insights"),
)

billing_agent = Agent(
    model='gemini-2.0-flash-001',
    name='BillingAgent',
    description='Agent for managing and retrieving billing information',
    instruction="""You are a billing management assistant. You can fetch user bills,
provide billing history, and help with bill organization and retrieval.""",
    tools=toolbox_client.load_toolset("billing"),
)

split_calculation_agent = Agent(
    model='gemini-2.0-flash-001',
    name='SplitCalculationAgent',
    description='Agent for calculating bill splits and shares',
    instruction="""You are a bill splitting specialist. You can calculate equal shares for shared bills
and help distribute costs fairly among multiple users.""",
    tools=toolbox_client.load_toolset("split_calculation"),
)

reporting_agent = Agent(
    model='gemini-2.0-flash-001',
    name='ReportingAgent',
    description='Agent for generating comprehensive user reports',
    instruction="""You are a reporting specialist. You can generate comprehensive user reports
including spending summaries, debt status, and inventory information.""",
    tools=toolbox_client.load_toolset("reporting"),
    sub_agents=[inventory_agent, debt_tracking_agent , analytics_agent , billing_agent , split_calculation_agent , reporting_agent],
)

categorization_agent = Agent(
    model='gemini-2.0-flash-001',
    name='CategorizationAgent',
    description='Agent for categorizing bills and expenses',
    instruction="""You are an expert at categorizing bills and expenses into appropriate categories.
You can analyze bill descriptions and assign them to categories like grocery, travel, or spending.""",
    sub_agents=[inventory_agent, debt_tracking_agent , analytics_agent , billing_agent , split_calculation_agent , reporting_agent],
)

user_details_agent = Agent(
    model='gemini-2.0-flash-001',
    name='UserDetailsAgent',
    description='Agent for collecting and managing user information',
    instruction="""You are a helpful assistant that collects and manages user information. 
You can ask for user details and handle user registration processes.""",
    sub_agents=[categorization_agent],
)