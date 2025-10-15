from neo4j import GraphDatabase

URI = "neo4j+ssc://acee5b47.databases.neo4j.io"
AUTH = ("neo4j", "tqpiqXSH-dtew88hfzABiX_AI-ZqtFNO6q0iVzT_hx4")  # Replace with your actual password if needed

driver = GraphDatabase.driver(URI, auth=AUTH)

def delete_knowledge_graph(tx):
    tx.run("MATCH (n) DETACH DELETE n")

with driver.session() as session:
    session.execute_write(delete_knowledge_graph)
    print("🗑️ All nodes and relationships deleted!")


# Ensure uniqueness constraints
def create_constraints(tx):
    tx.run("""
        CREATE CONSTRAINT user_name_unique IF NOT EXISTS
        FOR (u:User) REQUIRE u.name IS UNIQUE
    """)
    tx.run("""
        CREATE CONSTRAINT bill_id_unique IF NOT EXISTS
        FOR (b:Bill) REQUIRE b.id IS UNIQUE
    """)


# Insert one complete bill record
def insert_bill(tx, bill_data):
    tx.run("""
        MERGE (payer:User {name: $payer})
        MERGE (bill:Bill {id: $bill_id})
        SET bill.date = $date, bill.total = $total
        MERGE (payer)-[:PAID]->(bill)

        WITH bill, payer
        UNWIND $shared_users AS su
            MERGE (u:User {name: su.name})
            MERGE (bill)-[r:SHARED_WITH]->(u)
            SET r.share = su.share

        WITH bill
        UNWIND $categories AS cat
            MERGE (c:Category {name: cat})
            MERGE (bill)-[:HAS_CATEGORY]->(c)
    """, bill_data)

bills = [
    {
        "payer": "Alice",
        "bill_id": "B001",
        "date": "2025-07-25",
        "total": 500.0,
        "shared_users": [
            {"name": "Alice", "share": 0.6},
            {"name": "Bob", "share": 0.4}
        ],
        "categories": ["Groceries", "Home"]
    },
    {
        "payer": "Charlie",
        "bill_id": "B002",
        "date": "2025-07-26",
        "total": 300.0,
        "shared_users": [
            {"name": "Charlie", "share": 0.5},
            {"name": "Bob", "share": 0.5}
        ],
        "categories": ["Dining"]
    },
    {
        "payer": "Bob",
        "bill_id": "B003",
        "date": "2025-07-27",
        "total": 900.0,
        "shared_users": [
            {"name": "Bob", "share": 0.4},
            {"name": "Alice", "share": 0.3},
            {"name": "Charlie", "share": 0.3}
        ],
        "categories": ["Travel", "Lodging"]
    }
]

# Insert each bill
with driver.session() as session:
    for bill in bills:
        session.execute_write(insert_bill, bill)
        print(f"✅ Bill {bill['bill_id']} inserted.")

driver.close()