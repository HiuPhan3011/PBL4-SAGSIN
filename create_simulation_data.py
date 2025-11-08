"""
Quick script to create simulation data in MongoDB
Run this AFTER starting the server to populate the database
"""

import pymongo
import random
import time
from datetime import datetime

def create_simulation_data(node_count=15, link_density=0.3):
    """
    Create simulation data directly in MongoDB
    
    Args:
        node_count: Number of nodes to create (default: 15)
        link_density: Probability of link creation between nodes (default: 0.3)
    """
    
    print("=" * 60)
    print("🎬 SAGSIN SIMULATION DATA CREATOR")
    print("=" * 60)
    
    # Connect to MongoDB
    try:
        client = pymongo.MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=5000)
        client.server_info()  # Test connection
        print("✅ Connected to MongoDB")
    except Exception as e:
        print(f"❌ Failed to connect to MongoDB: {e}")
        print("   Make sure MongoDB is running!")
        return
    
    db = client["sagsin_network"]
    
    # Clear existing data
    print("\n🧹 Clearing existing data...")
    db.nodes.delete_many({})
    db.links.delete_many({})
    print("   ✓ Cleared nodes and links")
    
    # Create nodes
    print(f"\n🔨 Creating {node_count} nodes...")
    node_types = ['SATELLITE', 'UAV', 'GROUND', 'SEA', 'SATELLITE', 'UAV', 'GROUND']
    nodes_data = []
    
    for i in range(1, node_count + 1):
        node_id = f'Node-{i}'
        node_type = node_types[(i - 1) % len(node_types)]
        
        # Position based on node type
        if node_type == 'SATELLITE':
            x, y, z = random.uniform(200, 800), random.uniform(200, 800), random.uniform(500, 800)
        elif node_type == 'UAV':
            x, y, z = random.uniform(300, 700), random.uniform(300, 700), random.uniform(100, 300)
        elif node_type == 'GROUND':
            x, y, z = random.uniform(200, 800), random.uniform(200, 800), random.uniform(0, 20)
        elif node_type == 'SEA':
            x, y, z = random.uniform(100, 900), random.uniform(100, 900), random.uniform(0, 10)
        
        node_data = {
            'node_id': node_id,
            'node_type': node_type,
            'position': {
                'x': round(x, 2),
                'y': round(y, 2),
                'z': round(z, 2)
            },
            'status': 'active',
            'timestamp': time.time(),
            'resources': {
                'max_bandwidth': round(random.uniform(10, 100), 2),
                'energy': random.randint(50, 100),
                'memory': random.randint(512, 2048)
            }
        }
        nodes_data.append(node_data)
        print(f"   ✓ Created {node_type} node: {node_id}")
    
    # Insert nodes
    if nodes_data:
        db.nodes.insert_many(nodes_data)
        print(f"\n✅ Inserted {len(nodes_data)} nodes into database")
    
    # Create links
    print(f"\n🔗 Creating links (density: {link_density})...")
    links_data = []
    node_ids = [n['node_id'] for n in nodes_data]
    
    if node_count >= 2:
        for i in range(node_count):
            for j in range(i + 1, node_count):
                if random.random() < link_density:
                    link_data = {
                        'from_node': node_ids[i],
                        'to_node': node_ids[j],
                        'current_delay': round(random.uniform(5, 50), 2),
                        'available_bandwidth': round(random.uniform(50, 200), 2),
                        'packet_loss': round(random.uniform(0.1, 2.0), 2),
                        'status': 'connected',
                        'timestamp': time.time()
                    }
                    links_data.append(link_data)
    
    # Insert links
    if links_data:
        db.links.insert_many(links_data)
        print(f"✅ Inserted {len(links_data)} links into database")
    
    # Summary
    print("\n" + "=" * 60)
    print("🎉 SIMULATION DATA CREATED SUCCESSFULLY!")
    print("=" * 60)
    print(f"📊 Statistics:")
    print(f"   • Total Nodes: {len(nodes_data)}")
    print(f"   • SATELLITE: {sum(1 for n in nodes_data if n['node_type'] == 'SATELLITE')}")
    print(f"   • UAV: {sum(1 for n in nodes_data if n['node_type'] == 'UAV')}")
    print(f"   • GROUND: {sum(1 for n in nodes_data if n['node_type'] == 'GROUND')}")
    print(f"   • SEA: {sum(1 for n in nodes_data if n['node_type'] == 'SEA')}")
    print(f"   • Total Links: {len(links_data)}")
    print("=" * 60)
    print("\n✅ Now you can:")
    print("   1. Click 'REFRESH NODES' in Client App")
    print("   2. View nodes in 3D Dashboard")
    print("   3. Run PSO Optimization")
    print("=" * 60)


def main():
    """Main function with menu"""
    print("\n" + "=" * 60)
    print("SAGSIN SIMULATION DATA CREATOR")
    print("=" * 60)
    print("\nOptions:")
    print("  1. Create default simulation (15 nodes, 30% link density)")
    print("  2. Create custom simulation")
    print("  3. Clear all data")
    print("  4. Show current statistics")
    print("  5. Exit")
    print("=" * 60)
    
    choice = input("\nEnter your choice (1-5): ").strip()
    
    if choice == '1':
        create_simulation_data(15, 0.3)
    
    elif choice == '2':
        try:
            node_count = int(input("Enter number of nodes (default 15): ") or "15")
            link_density = float(input("Enter link density 0-1 (default 0.3): ") or "0.3")
            create_simulation_data(node_count, link_density)
        except ValueError:
            print("❌ Invalid input!")
    
    elif choice == '3':
        confirm = input("⚠️  Clear ALL data? (yes/no): ").strip().lower()
        if confirm == 'yes':
            try:
                client = pymongo.MongoClient("mongodb://localhost:27017/")
                db = client["sagsin_network"]
                db.nodes.delete_many({})
                db.links.delete_many({})
                print("✅ All data cleared!")
            except Exception as e:
                print(f"❌ Error: {e}")
    
    elif choice == '4':
        try:
            client = pymongo.MongoClient("mongodb://localhost:27017/")
            db = client["sagsin_network"]
            node_count = db.nodes.count_documents({})
            link_count = db.links.count_documents({})
            print(f"\n📊 Current Statistics:")
            print(f"   • Nodes: {node_count}")
            print(f"   • Links: {link_count}")
        except Exception as e:
            print(f"❌ Error: {e}")
    
    elif choice == '5':
        print("👋 Goodbye!")
        return
    
    else:
        print("❌ Invalid choice!")


if __name__ == "__main__":
    main()