#!/usr/bin/env python3
"""
Script to populate Neo4j database with existing users from a.json
This will help generate actual recommendations instead of empty results.
"""
import json
from recommendation_service import RecommendationService

def load_and_populate_users():
    """Load users from a.json and populate Neo4j database"""
    
    print("🚀 Starting database population...")
    
    # Initialize recommendation service
    try:
        service = RecommendationService()
        print("✅ Connected to Neo4j")
    except Exception as e:
        print(f"❌ Failed to connect to Neo4j: {e}")
        return
    
    # Load users from a.json
    try:
        with open('a.json', 'r') as f:
            users = json.load(f)
        print(f"📄 Loaded {len(users)} users from a.json")
    except Exception as e:
        print(f"❌ Failed to load a.json: {e}")
        return
    
    # Clear existing data
    try:
        with service.driver.session() as session:
            session.run("MATCH (n) DETACH DELETE n")
        print("🗑️  Cleared existing data from Neo4j")
    except Exception as e:
        print(f"⚠️  Warning: Could not clear existing data: {e}")
    
    # Process each user
    successful = 0
    failed = 0
    
    for i, user in enumerate(users, 1):
        try:
            # Fix data format issues
            user_data = user.copy()
            
            # Convert string arrays to actual arrays
            if isinstance(user_data.get("skills"), str):
                try:
                    user_data["skills"] = json.loads(user_data["skills"])
                except:
                    user_data["skills"] = []
            
            if isinstance(user_data.get("interests"), str):
                try:
                    user_data["interests"] = json.loads(user_data["interests"])
                except:
                    user_data["interests"] = []
            
            # Ensure required fields exist
            if not user_data.get("skills"):
                user_data["skills"] = []
            if not user_data.get("interests"):
                user_data["interests"] = []
            
            # Format last_active for Neo4j
            if user_data.get("last_active"):
                user_data["last_active"] = user_data["last_active"].replace(" ", "T")
            
            # Add user to graph (without generating recommendations)
            with service.driver.session() as session:
                session.execute_write(service.add_user_to_graph, user_data)
            
            successful += 1
            print(f"✅ [{i}/{len(users)}] Added user: {user_data['user_id']}")
            
        except Exception as e:
            failed += 1
            print(f"❌ [{i}/{len(users)}] Failed to add user {user.get('user_id', 'Unknown')}: {e}")
    
    # Show final statistics
    print("\n" + "="*50)
    print(f"📊 Population Complete!")
    print(f"✅ Successfully added: {successful} users")
    print(f"❌ Failed to add: {failed} users")
    print(f"📈 Total in database: {successful} users")
    
    # Get graph statistics
    try:
        stats = service.get_graph_stats()
        if "error" not in stats:
            print(f"\n📈 Graph Statistics:")
            print(f"   👥 Users: {stats['total_users']}")
            print(f"   🛠️  Skills: {stats['total_skills']}")
            print(f"   ❤️  Interests: {stats['total_interests']}")
            print(f"   🏢 Companies: {stats['total_companies']}")
    except Exception as e:
        print(f"⚠️  Could not get graph stats: {e}")
    
    # Close connection
    service.close()
    print("\n🎉 Database population completed!")
    print("💡 Now your API should return actual recommendations!")

if __name__ == "__main__":
    load_and_populate_users()
