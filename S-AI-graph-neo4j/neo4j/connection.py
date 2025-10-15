from neo4j import GraphDatabase

URI = "neo4j+ssc://acee5b47.databases.neo4j.io"  # Aura's secure URI
AUTH = ("neo4j", "tqpiqXSH-dtew88hfzABiX_AI-ZqtFNO6q0iVzT_hx4")  # Replace with your actual password if needed

driver = GraphDatabase.driver(URI, auth=AUTH)

# Sample to create a knowledge Graph
# def create_sample_kg(tx):
#     tx.run("""
#         CREATE (a:Person {name: 'Alice', age: 30})
#         CREATE (b:Person {name: 'Bob', age: 35})
#         CREATE (c:Company {name: 'Neo4j'})
#         CREATE (d:Company {name: 'Microsoft'})
#         CREATE (a)-[:WORKS_FOR]->(c)
#         CREATE (b)-[:WORKS_FOR]->(d)
#         CREATE (a)-[:KNOWS]->(b)
#     """)
#
# with driver.session() as session:
#     session.execute_write(create_sample_kg)
#     print("✅ Sample Knowledge Graph Created")


# #Sample to delete a knowledge Graph
def delete_knowledge_graph(tx):
    tx.run("MATCH (n) DETACH DELETE n")

with driver.session() as session:
    session.execute_write(delete_knowledge_graph)
    print("🗑️ All nodes and relationships deleted!")

