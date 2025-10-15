from neo4j import GraphDatabase
import uuid

# Connect to Neo4j
from neo4j import GraphDatabase

URI = "neo4j+ssc://acee5b47.databases.neo4j.io"
AUTH = ("neo4j", "tqpiqXSH-dtew88hfzABiX_AI-ZqtFNO6q0iVzT_hx4")  # Replace with your actual password if needed

driver = GraphDatabase.driver(URI, auth=AUTH)

def delete_knowledge_graph(tx):
    tx.run("MATCH (n) DETACH DELETE n")

with driver.session() as session:
    session.execute_write(delete_knowledge_graph)
    print("🗑️ All nodes and relationships deleted!")

users_data = [
    {
        "id": "user_001",
        "name": "Sai Santhosh",
        "email": "sai@example.com",
        "location": {"city": "Coimbatore", "country": "India"},
        "grocery_inventory": [
            {"name": "Milk", "quantity": 2, "unit": "liters", "perishable": True, "shelf_life_days": 5},
            {"name": "Rice", "quantity": 5, "unit": "kg", "perishable": False, "shelf_life_days": 180}
        ]
    },
    {
        "id": "user_002",
        "name": "Anjali Rao",
        "email": "anjali@example.com",
        "location": {"city": "Mumbai", "country": "India"},
        "grocery_inventory": [
            {"name": "Eggs", "quantity": 12, "unit": "pieces", "perishable": True, "shelf_life_days": 7},
            {"name": "Sugar", "quantity": 1, "unit": "kg", "perishable": False, "shelf_life_days": 365}
        ]
    },
    {
        "id": "user_003",
        "name": "Rahul Mehta",
        "email": "rahul@example.com",
        "location": {"city": "Delhi", "country": "India"},
        "grocery_inventory": [
            {"name": "Apples", "quantity": 6, "unit": "pieces", "perishable": True, "shelf_life_days": 10},
            {"name": "Dal", "quantity": 3, "unit": "kg", "perishable": False, "shelf_life_days": 180}
        ]
    },
    {
        "id": "user_004",
        "name": "Priya Sharma",
        "email": "priya@example.com",
        "location": {"city": "Chennai", "country": "India"},
        "grocery_inventory": [
            {"name": "Banana", "quantity": 6, "unit": "pieces", "perishable": True, "shelf_life_days": 3},
            {"name": "Salt", "quantity": 1, "unit": "kg", "perishable": False, "shelf_life_days": 730}
        ]
    },
    {
        "id": "user_005",
        "name": "Karan Verma",
        "email": "karan@example.com",
        "location": {"city": "Bangalore", "country": "India"},
        "grocery_inventory": [
            {"name": "Bread", "quantity": 1, "unit": "loaf", "perishable": True, "shelf_life_days": 5},
            {"name": "Cooking Oil", "quantity": 2, "unit": "liters", "perishable": False, "shelf_life_days": 365}
        ]
    }
]

bills_data = [
    {
        "id": "bill_1001",
        "store_name": "Big Bazaar",
        "timestamp": "2025-07-20T18:45:00Z",
        "total_amount": 850.00,
        "payment_method": "UPI",
        "categories": ["Groceries", "Personal Care"],
        "primary_payee": "user_001",
        "participants": [
            {"id": "user_001", "share_amount": 425.00, "status": "pending"},
            {"id": "user_002", "share_amount": 425.00, "status": "paid"}
        ],
        "items": [
            {"id": "item_001", "name": "Toothpaste", "quantity": 1, "unit": "piece", "category": "Personal Care"},
            {"id": "item_002", "name": "Wheat Flour", "quantity": 2, "unit": "kg", "category": "Groceries"}
        ]
    },
    {
        "id": "bill_1002",
        "store_name": "D-Mart",
        "timestamp": "2025-07-21T14:30:00Z",
        "total_amount": 1200.00,
        "payment_method": "Card",
        "categories": ["Groceries"],
        "primary_payee": "user_002",
        "participants": [
            {"id": "user_002", "share_amount": 600.00, "status": "paid"},
            {"id": "user_003", "share_amount": 600.00, "status": "pending"}
        ],
        "items": [
            {"id": "item_003", "name": "Rice", "quantity": 5, "unit": "kg", "category": "Groceries"}
        ]
    },
    {
        "id": "bill_1003",
        "store_name": "Reliance Fresh",
        "timestamp": "2025-07-22T09:15:00Z",
        "total_amount": 450.00,
        "payment_method": "Cash",
        "categories": ["Fruits"],
        "primary_payee": "user_003",
        "participants": [
            {"id": "user_003", "share_amount": 225.00, "status": "paid"},
            {"id": "user_004", "share_amount": 225.00, "status": "paid"}
        ],
        "items": [
            {"id": "item_004", "name": "Apple", "quantity": 6, "unit": "pieces", "category": "Fruits"}
        ]
    },
    {
        "id": "bill_1004",
        "store_name": "More Supermarket",
        "timestamp": "2025-07-23T17:00:00Z",
        "total_amount": 980.00,
        "payment_method": "Credit Card",
        "categories": ["Snacks", "Drinks"],
        "primary_payee": "user_004",
        "participants": [
            {"id": "user_004", "share_amount": 490.00, "status": "paid"},
            {"id": "user_005", "share_amount": 490.00, "status": "pending"}
        ],
        "items": [
            {"id": "item_005", "name": "Chips", "quantity": 4, "unit": "packets", "category": "Snacks"},
            {"id": "item_006", "name": "Juice", "quantity": 2, "unit": "liters", "category": "Drinks"}
        ]
    },
    {
        "id": "bill_1005",
        "store_name": "Nature’s Basket",
        "timestamp": "2025-07-24T20:30:00Z",
        "total_amount": 660.00,
        "payment_method": "UPI",
        "categories": ["Groceries"],
        "primary_payee": "user_005",
        "participants": [
            {"id": "user_005", "share_amount": 330.00, "status": "paid"},
            {"id": "user_001", "share_amount": 330.00, "status": "pending"}
        ],
        "items": [
            {"id": "item_007", "name": "Bread", "quantity": 1, "unit": "loaf", "category": "Groceries"},
            {"id": "item_008", "name": "Butter", "quantity": 1, "unit": "pack", "category": "Groceries"}
        ]
    }
]

def insert_data(tx):
    for user in users_data:
        tx.run("""
            MERGE (u:User {id: $id})
            SET u.name = $name, u.email = $email, u.city = $city, u.country = $country
        """, id=user["id"], name=user["name"], email=user["email"],
             city=user["location"]["city"], country=user["location"]["country"])

        for item in user["grocery_inventory"]:
            tx.run("""
                CREATE (g:Inventory {
                    name: $name, quantity: $quantity, unit: $unit,
                    perishable: $perishable, shelf_life_days: $shelf_life
                })
                WITH g
                MATCH (u:User {id: $user_id})
                MERGE (u)-[:OWNS]->(g)
            """, name=item["name"], quantity=item["quantity"], unit=item["unit"],
                 perishable=item["perishable"], shelf_life=item["shelf_life_days"],
                 user_id=user["id"])

    for bill in bills_data:
        tx.run("""
            MERGE (b:Bill {
                id: $id, store_name: $store_name, timestamp: $timestamp,
                total_amount: $total_amount, payment_method: $payment_method
            })
            SET b.categories = $categories
        """, id=bill["id"], store_name=bill["store_name"],
             timestamp=bill["timestamp"], total_amount=bill["total_amount"],
             payment_method=bill["payment_method"], categories=bill["categories"])

        # Primary payee relationship
        tx.run("""
            MATCH (u:User {id: $uid}), (b:Bill {id: $bid})
            MERGE (u)-[:PRIMARY_PAYEE]->(b)
        """, uid=bill["primary_payee"], bid=bill["id"])

        # Participants
        for p in bill["participants"]:
            tx.run("""
                MATCH (u:User {id: $uid}), (b:Bill {id: $bid})
                MERGE (u)-[r:PARTICIPATED_IN]->(b)
                SET r.share_amount = $amount, r.status = $status
            """, uid=p["id"], bid=bill["id"],
                 amount=p["share_amount"], status=p["status"])

        # Items
        for item in bill["items"]:
            tx.run("""
                CREATE (i:Item {
                    id: $id, name: $name, quantity: $quantity,
                    unit: $unit, category: $category
                })
                WITH i
                MATCH (b:Bill {id: $bid})
                MERGE (b)-[:CONTAINS]->(i)
            """, id=item["id"], name=item["name"], quantity=item["quantity"],
                 unit=item["unit"], category=item["category"], bid=bill["id"])

with driver.session() as session:
    session.execute_write(insert_data)

print("Data inserted successfully.")