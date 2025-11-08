import pymongo

def initialize_database():
    try:
        client = pymongo.MongoClient("mongodb://localhost:27017/")
        db = client["sagsin_network"]
        
        collections = ['nodes', 'links', 'optimization_history']
        for coll_name in collections:
            if coll_name not in db.list_collection_names():
                db.create_collection(coll_name)
                print(f"✅ Created collection: {coll_name}")
        
        db.nodes.create_index("node_id", unique=True)
        db.links.create_index([("from_node", 1), ("to_node", 1)])
        db.optimization_history.create_index("timestamp")
        
        print("🎉 Database initialized successfully!")
        
    except Exception as e:
        print(f"❌ Database initialization failed: {e}")

if __name__ == '__main__':
    initialize_database()