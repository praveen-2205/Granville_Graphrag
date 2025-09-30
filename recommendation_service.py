import json
from datetime import datetime
from typing import List, Dict, Optional
from neo4j import GraphDatabase

class RecommendationService:
    """
    Refactored recommendation engine as a service class for FastAPI integration.
    Removes file I/O dependencies and provides direct JSON input/output.
    """
    
    def __init__(self):
        # Database connection details
        self.URI = "neo4j+s://e6144976.databases.neo4j.io"
        self.AUTH = ("neo4j", "k1JnpFCX2B99Ena90Q1gZe5UZPk5HUlvr_USXq_0DNc")
        self.driver = None
        self._connect()
    
    def _connect(self):
        """Initialize Neo4j connection"""
        try:
            self.driver = GraphDatabase.driver(self.URI, auth=self.AUTH)
            self.driver.verify_connectivity()
            print("✅ Neo4j connection established")
        except Exception as e:
            print(f"❌ Failed to connect to Neo4j: {e}")
            raise
    
    def add_user_to_graph(self, tx, user_data: Dict):
        """
        Add a single user to the Neo4j graph with normalized data.
        """
        query = """
        // Create the User node and set its properties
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
    
    def get_total_users_count(self, tx) -> int:
        """Get total number of users in the database"""
        query = "MATCH (u:User) RETURN COUNT(u) AS total"
        result = tx.run(query).single()
        return result["total"] if result else 0
    
    def generate_recommendations(self, tx, user_id: str, limit: int = 10) -> List[Dict]:
        """
        Find and rank users based on shared interests.
        Returns recommendations with dynamic limit based on database size.
        """
        query = """
        MATCH (newUser:User {userId: $userId})
        MATCH (newUser)-[:IS_INTERESTED_IN]->(interest:Interest)<-[:IS_INTERESTED_IN]-(recommendedUser:User)
        WHERE newUser <> recommendedUser
        WITH recommendedUser, COUNT(interest) AS sharedInterests
        ORDER BY sharedInterests DESC
        LIMIT $limit
        RETURN recommendedUser.userId AS userId, sharedInterests
        """
        results = tx.run(query, userId=user_id, limit=limit)
        return [{"user_id": record["userId"], "shared_interests": record["sharedInterests"]} for record in results]
    
    def generate_fallback_recommendations(self, tx, user_id: str, limit: int) -> List[Dict]:
        """
        Generate fallback recommendations based on skills, job titles, or companies
        when no interest-based matches are found.
        """
        query = """
        MATCH (newUser:User {userId: $userId})
        MATCH (recommendedUser:User)
        WHERE newUser <> recommendedUser
        
        // Calculate similarity score based on multiple factors
        WITH newUser, recommendedUser,
             // Shared skills
             SIZE([(newUser)-[:HAS_SKILL]->(s:Skill)<-[:HAS_SKILL]-(recommendedUser) | s]) AS sharedSkills,
             // Same job title
             CASE WHEN EXISTS((newUser)-[:WORKS_AS]->(j:Job)<-[:WORKS_AS]-(recommendedUser)) THEN 1 ELSE 0 END AS sameJob,
             // Same company
             CASE WHEN EXISTS((newUser)-[:WORKS_AT]->(c:Company)<-[:WORKS_AT]-(recommendedUser)) THEN 2 ELSE 0 END AS sameCompany,
             // Same location
             CASE WHEN EXISTS((newUser)-[:LIVES_IN]->(l:Location)<-[:LIVES_IN]-(recommendedUser)) THEN 1 ELSE 0 END AS sameLocation
        
        WITH recommendedUser, (sharedSkills * 2 + sameJob + sameCompany + sameLocation) AS similarityScore
        WHERE similarityScore > 0
        ORDER BY similarityScore DESC
        LIMIT $limit
        RETURN recommendedUser.userId AS userId, similarityScore AS shared_interests
        """
        results = tx.run(query, userId=user_id, limit=limit)
        return [{"user_id": record["userId"], "shared_interests": record["shared_interests"]} for record in results]
    
    def get_user_details(self, tx, user_ids: List[str]) -> List[Dict]:
        """
        Get detailed user information for recommended user IDs.
        """
        query = """
        MATCH (u:User)
        WHERE u.userId IN $user_ids
        OPTIONAL MATCH (u)-[:WORKS_AS]->(j:Job)
        OPTIONAL MATCH (u)-[:WORKS_AT]->(c:Company)
        OPTIONAL MATCH (u)-[:LIVES_IN]->(l:Location)
        OPTIONAL MATCH (u)-[:HAS_SKILL]->(s:Skill)
        OPTIONAL MATCH (u)-[:IS_INTERESTED_IN]->(i:Interest)
        RETURN u.userId AS user_id,
               u.bio AS bio,
               u.education AS education,
               u.avatarUrl AS avatar_url,
               u.is_public AS is_public,
               u.city AS city,
               j.title AS job_title,
               c.name AS company,
               l.country AS country,
               collect(DISTINCT s.name) AS skills,
               collect(DISTINCT i.name) AS interests
        """
        results = tx.run(query, user_ids=user_ids)
        return [dict(record) for record in results]
    
    def process_new_user_and_get_recommendations(self, user_data: Dict) -> Dict:
        """
        Main service method: Add new user to graph and generate recommendations.
        
        Args:
            user_data: Dictionary containing user information
            
        Returns:
            Dictionary with recommendations and metadata
        """
        try:
            # Format the last_active field for Neo4j compatibility
            if user_data.get("last_active"):
                user_data["last_active"] = user_data["last_active"].replace(" ", "T")
            
            # Fix skills and interests if they're stored as strings instead of arrays
            import json as json_module
            if isinstance(user_data.get("skills"), str):
                try:
                    user_data["skills"] = json_module.loads(user_data["skills"])
                except:
                    user_data["skills"] = []
            
            if isinstance(user_data.get("interests"), str):
                try:
                    user_data["interests"] = json_module.loads(user_data["interests"])
                except:
                    user_data["interests"] = []
            
            # Ensure skills and interests are lists
            if not isinstance(user_data.get("skills"), list):
                user_data["skills"] = []
            if not isinstance(user_data.get("interests"), list):
                user_data["interests"] = []
            
            with self.driver.session() as session:
                # 1. Add the new user to the graph
                session.execute_write(self.add_user_to_graph, user_data)
                print(f"✅ Added user {user_data['user_id']} to Neo4j graph")
                
                # 2. Get total users count to determine recommendation strategy
                total_users = session.execute_read(self.get_total_users_count)
                print(f"📊 Total users in database: {total_users}")
                
                # 3. Determine recommendation count based on database size
                if total_users <= 10:
                    # For small databases (≤10 users), recommend up to 5 or (total-1) users
                    recommendation_limit = min(5, total_users - 1)  # -1 to exclude the new user
                    print(f"🎯 Small database mode: targeting {recommendation_limit} recommendations")
                else:
                    # For larger databases (>10 users), recommend 15 users
                    recommendation_limit = 15
                    print(f"🎯 Large database mode: targeting {recommendation_limit} recommendations")
                
                # Ensure we don't try to recommend more users than exist
                recommendation_limit = max(0, min(recommendation_limit, total_users - 1))
                
                if recommendation_limit == 0:
                    return {
                        "success": True,
                        "user_id": user_data['user_id'],
                        "recommendations": [],
                        "total_recommendations": 0,
                        "message": "No other users in database to recommend",
                        "timestamp": datetime.now().isoformat()
                    }
                
                # 4. Generate recommendations based on shared interests
                recommendations = session.execute_read(
                    self.generate_recommendations, 
                    user_data['user_id'],
                    recommendation_limit
                )
                
                # 5. If we don't have enough interest-based recommendations, use fallback
                if len(recommendations) < min(3, recommendation_limit):
                    print(f"⚠️  Only {len(recommendations)} interest-based matches found, using fallback recommendations")
                    fallback_recommendations = session.execute_read(
                        self.generate_fallback_recommendations,
                        user_data['user_id'],
                        recommendation_limit
                    )
                    
                    # Combine and deduplicate recommendations
                    existing_user_ids = {rec['user_id'] for rec in recommendations}
                    for fallback_rec in fallback_recommendations:
                        if fallback_rec['user_id'] not in existing_user_ids and len(recommendations) < recommendation_limit:
                            recommendations.append(fallback_rec)
                            existing_user_ids.add(fallback_rec['user_id'])
                
                if not recommendations:
                    return {
                        "success": True,
                        "user_id": user_data['user_id'],
                        "recommendations": [],
                        "total_recommendations": 0,
                        "message": "No suitable recommendations found for this user",
                        "timestamp": datetime.now().isoformat()
                    }
                
                # 6. Get detailed information for recommended users
                recommended_user_ids = [rec['user_id'] for rec in recommendations]
                user_details = session.execute_read(
                    self.get_user_details, 
                    recommended_user_ids
                )
                
                # 7. Combine recommendation scores with user details
                user_details_map = {user['user_id']: user for user in user_details}
                final_recommendations = []
                
                for rec in recommendations:
                    user_id = rec['user_id']
                    if user_id in user_details_map:
                        user_info = user_details_map[user_id]
                        user_info['shared_interests_count'] = rec['shared_interests']
                        final_recommendations.append(user_info)
                
                print(f"✅ Generated {len(final_recommendations)} recommendations for user {user_data['user_id']} (Database size: {total_users})")
                
                return {
                    "success": True,
                    "user_id": user_data['user_id'],
                    "recommendations": final_recommendations,
                    "total_recommendations": len(final_recommendations),
                    "database_size": total_users,
                    "recommendation_strategy": "small_database" if total_users <= 10 else "large_database",
                    "timestamp": datetime.now().isoformat()
                }
                
        except Exception as e:
            print(f"❌ Error processing user {user_data.get('user_id', 'Unknown')}: {e}")
            return {
                "success": False,
                "user_id": user_data.get('user_id', 'Unknown'),
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def get_graph_stats(self) -> Dict:
        """
        Get statistics about the current graph state.
        """
        try:
            with self.driver.session() as session:
                query = """
                MATCH (u:User) 
                OPTIONAL MATCH (u)-[:HAS_SKILL]->(s:Skill)
                OPTIONAL MATCH (u)-[:IS_INTERESTED_IN]->(i:Interest)
                OPTIONAL MATCH (u)-[:WORKS_AT]->(c:Company)
                RETURN 
                    COUNT(DISTINCT u) AS total_users,
                    COUNT(DISTINCT s) AS total_skills,
                    COUNT(DISTINCT i) AS total_interests,
                    COUNT(DISTINCT c) AS total_companies
                """
                result = session.run(query).single()
                return {
                    "total_users": result["total_users"],
                    "total_skills": result["total_skills"],
                    "total_interests": result["total_interests"],
                    "total_companies": result["total_companies"]
                }
        except Exception as e:
            return {"error": str(e)}
    
    def close(self):
        """Close the Neo4j connection"""
        if self.driver:
            self.driver.close()
            print("✅ Neo4j connection closed")
