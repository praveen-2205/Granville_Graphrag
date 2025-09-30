import os
import json
import time
from neo4j import GraphDatabase
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# --- Database Connection Details ---
URI = "neo4j+s://e6144976.databases.neo4j.io"
AUTH = ("neo4j", "k1JnpFCX2B99Ena90Q1gZe5UZPk5HUlvr_USXq_0DNc")
PROJECT_FOLDER = r"C:\Users\Anirudh31\Desktop\GraphRag\Granville_Graphrag"
INPUT_FILE = os.path.join(PROJECT_FOLDER, "a.json")
OUTPUT_FILE = os.path.join(PROJECT_FOLDER, "b.json")

# (The add_user_to_graph, load_data_from_json, and build_graphrag_index functions remain the same)
def add_user_to_graph(tx, user_data):
    """
    This final version NORMALIZES data (e.g., to lowercase) to ensure
    consistent matching for better recommendations.
    """
    query = """
    // Create the User node and set its propertihttps://console.neo4j.ioes
    MERGE (u:User {userId: $user_id})
    SET 
        u.bio = $bio,
        u.education = $education,
        u.avatarUrl = $avatar_url,
        u.is_public = $is_public,
        u.city = $city,
        u.last_active = datetime($last_active)

    // --- Create relationships using NORMALIZED (lowercase) data ---

    // Use toLower() for job title
    MERGE (j:Job {title: toLower($job_title)})
    MERGE (u)-[:WORKS_AS]->(j)

    // Use toLower() for company name
    MERGE (c:Company {name: toLower($company)})
    MERGE (u)-[:WORKS_AT]->(c)

    MERGE (l:Location {city: $city, country: $country})
    MERGE (u)-[:LIVES_IN]->(l)
    
    // Use toLower() for education
    MERGE (e:Education {name: toLower($education)})
    MERGE (u)-[:HAS_EDUCATION]->(e)

    // Unwind and normalize skills
    WITH u
    UNWIND $skills AS skill_name
    MERGE (s:Skill {name: toLower(skill_name)})
    MERGE (u)-[:HAS_SKILL]->(s)

    // Unwind and normalize interests
    WITH u
    UNWIND $interests AS interest_name
    MERGE (i:Interest {name: toLower(interest_name)})
    MERGE (u)-[:IS_INTERESTED_IN]->(i)
    """
    tx.run(query, user_data)

def load_data_from_json(driver, file_path):
    """
    Reads user data and loads it into Neo4j.
    This version FIXES the date format issue and has better error reporting.
    """
    try:
        with open(file_path, 'r') as f:
            data = json.load(f)
        user_count = len(data)
        print(f"Found {user_count} users in {file_path}. Ingesting now...")
        
        with driver.session() as session:
            session.run("MATCH (n) DETACH DELETE n")
            print("  - Cleared old data from the database.")
            
            # Loop through and process each user record
            for user_record in data:
                # FIX: Reformat the 'last_active' string to be compatible with Neo4j
                if user_record.get("last_active"):
                    user_record["last_active"] = user_record["last_active"].replace(" ", "T")
                
                session.execute_write(add_user_to_graph, user_record)
                print(f"  - Processed user: {user_record['user_id']}") # This line should now appear
        
        print("\n✅ Initial data ingestion complete.")
        return user_count

    except json.JSONDecodeError as e:
        print(f"\n❌ FATAL ERROR: Could not read a.json. It may be malformed. Details: {e}")
        return -1
    except Exception as e:
        # IMPROVED ERROR REPORTING: This will now tell us the exact problem if it happens again.
        print(f"\n❌ FATAL ERROR during data ingestion. The script cannot continue.")
        print(f"   Problem occurred for user: {user_record.get('user_id', 'Unknown')}")
        print(f"   Error details: {e}")
        return -1

def build_graphrag_index(driver):
    """Placeholder for building the GraphRAG index."""
    print("\n⚙️  Starting GraphRAG indexing...")
    print("✅ GraphRAG index built successfully. (Conceptual step complete)")
    return True

# --- NEW: Recommendation Logic ---
def generate_recommendations(tx, new_user_id):
    """Finds and ranks users based on shared interests."""
    print(f"    - Finding recommendations for user: {new_user_id}")
    query = """
    MATCH (newUser:User {userId: $userId})
    MATCH (newUser)-[:IS_INTERESTED_IN]->(interest:Interest)<-[:IS_INTERESTED_IN]-(recommendedUser:User)
    WHERE newUser <> recommendedUser
    WITH recommendedUser, COUNT(interest) AS sharedInterests
    ORDER BY sharedInterests DESC
    LIMIT 10
    RETURN recommendedUser.userId AS userId, sharedInterests
    """
    results = tx.run(query, userId=new_user_id)
    return [{"user_id": record["userId"], "shared_interests": record["sharedInterests"]} for record in results]

def write_recommendations_to_file(all_users_data, recommended_ids, output_path):
    """Filters all user data to create the prioritized b.json file."""
    # Create a dictionary for quick lookups
    user_map = {user['user_id']: user for user in all_users_data}
    
    # Build the final list in the correct, prioritized order
    output_data = [user_map[rec['user_id']] for rec in recommended_ids if rec['user_id'] in user_map]
    
    with open(output_path, 'w') as f:
        json.dump(output_data, f, indent=4)
    print(f"    - Successfully wrote {len(output_data)} recommendations to {output_path}")

class MyEventHandler(FileSystemEventHandler):
    def __init__(self, driver, file_path, initial_user_count):
        self.driver = driver
        self.file_path = file_path
        self.known_user_count = initial_user_count

    def on_modified(self, event):
        if os.path.basename(event.src_path) == "a.json":
            # This outer print is fine, it just tells us a change happened
            print(f"\n🔔 Change detected in {event.src_path}!")
            try:
                with open(self.file_path, 'r') as f:
                    current_data = json.load(f)
                current_user_count = len(current_data)
                
                if current_user_count > self.known_user_count:
                    print(f"  -> New user detected! Processing...")
                    new_user = current_data[-1] # Get the newest user
                    
                    # --------------------------- #
                    # THE FIX IS RIGHT HERE:
                    # Reformat the 'last_active' string for the new user before sending it to the database
                    if new_user.get("last_active"):
                        new_user["last_active"] = new_user["last_active"].replace(" ", "T")
                    # --------------------------- #

                    with self.driver.session() as session:
                        # 1. Add the new user to the graph
                        session.execute_write(add_user_to_graph, new_user)
                        print(f"    - Added user {new_user['user_id']} to the graph.")
                        
                        # 2. Generate recommendations
                        recommendations = session.execute_read(generate_recommendations, new_user['user_id'])
                        
                        # 3. Write recommendations to b.json
                        if recommendations:
                            write_recommendations_to_file(current_data, recommendations, OUTPUT_FILE)
                        else:
                            print("    - No recommendations found for this user.")
                    
                    self.known_user_count = current_user_count
                # Removed the "No new users" print to make the log cleaner
            
            except Exception as e:
                print(f"  -> An error occurred while processing the file: {e}")

if __name__ == "__main__":
    try:
        with GraphDatabase.driver(URI, auth=AUTH) as driver:
            driver.verify_connectivity()
            print("✅ Connection to Neo4j successful!")
            
            initial_count = load_data_from_json(driver, INPUT_FILE)
            
            if initial_count != -1 and build_graphrag_index(driver):
                event_handler = MyEventHandler(driver, INPUT_FILE, initial_count)
                observer = Observer()
                observer.schedule(event_handler, path=PROJECT_FOLDER, recursive=False)
                observer.start()
                print(f"\n👂 Now watching for changes...")
                print("(Press Ctrl+C to stop)")
                
                try:
                    while True:
                        time.sleep(1)
                except KeyboardInterrupt:
                    observer.stop()
                observer.join()

    except Exception as e:
        print(f"❌ Failed to connect or run process: {e}")