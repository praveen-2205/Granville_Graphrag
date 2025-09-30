#!/usr/bin/env python3
"""
Test script to demonstrate dynamic recommendation behavior
"""
import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:8000"

def test_dynamic_recommendations():
    """Test the dynamic recommendation system"""
    print("🧪 Testing Dynamic Recommendation System")
    print("=" * 60)
    
    # First, populate the database with some users
    print("\n1️⃣ Populating database with test users...")
    
    test_users = [
        {
            "user_id": f"test-user-1-{datetime.now().strftime('%H%M%S')}",
            "job_title": "Software Engineer",
            "company": "TechCorp",
            "city": "Mumbai",
            "country": "India",
            "bio": "Full-stack developer passionate about web technologies",
            "skills": ["JavaScript", "React", "Node.js", "Python"],
            "interests": ["Web Development", "AI/ML", "Open Source"],
            "education": "B.Tech Computer Science",
            "is_public": True,
            "last_active": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        },
        {
            "user_id": f"test-user-2-{datetime.now().strftime('%H%M%S')}",
            "job_title": "Data Scientist",
            "company": "DataCorp",
            "city": "Bangalore",
            "country": "India",
            "bio": "Data scientist with expertise in machine learning",
            "skills": ["Python", "Machine Learning", "TensorFlow", "SQL"],
            "interests": ["AI/ML", "Data Science", "Deep Learning"],
            "education": "M.Tech Data Science",
            "is_public": True,
            "last_active": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        },
        {
            "user_id": f"test-user-3-{datetime.now().strftime('%H%M%S')}",
            "job_title": "Frontend Developer",
            "company": "WebCorp",
            "city": "Chennai",
            "country": "India",
            "bio": "Frontend specialist with React expertise",
            "skills": ["React", "JavaScript", "CSS", "HTML"],
            "interests": ["Web Development", "UI/UX", "Mobile Apps"],
            "education": "B.Sc Computer Science",
            "is_public": True,
            "last_active": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        },
        {
            "user_id": f"test-user-4-{datetime.now().strftime('%H%M%S')}",
            "job_title": "DevOps Engineer",
            "company": "CloudCorp",
            "city": "Delhi",
            "country": "India",
            "bio": "DevOps engineer with cloud expertise",
            "skills": ["Docker", "Kubernetes", "AWS", "Python"],
            "interests": ["Cloud Computing", "DevOps", "AI/ML"],
            "education": "B.Tech IT",
            "is_public": True,
            "last_active": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        },
        {
            "user_id": f"test-user-5-{datetime.now().strftime('%H%M%S')}",
            "job_title": "Mobile Developer",
            "company": "MobileCorp",
            "city": "Pune",
            "country": "India",
            "bio": "Mobile app developer with React Native experience",
            "skills": ["React Native", "JavaScript", "Swift", "Kotlin"],
            "interests": ["Mobile Apps", "Web Development", "Gaming"],
            "education": "B.Tech CSE",
            "is_public": True,
            "last_active": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
    ]
    
    # Add users one by one and test recommendations
    for i, user in enumerate(test_users, 1):
        print(f"\n📤 Adding user {i}: {user['job_title']}")
        
        try:
            response = requests.post(
                f"{BASE_URL}/generate-recommendations",
                json=user,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ User added successfully!")
                print(f"   📊 Database size: {data.get('database_size', 'Unknown')}")
                print(f"   🎯 Strategy: {data.get('recommendation_strategy', 'Unknown')}")
                print(f"   📈 Recommendations: {data['total_recommendations']}")
                
                if data['recommendations']:
                    print(f"   🔍 Top recommendation: {data['recommendations'][0]['job_title']} - {data['recommendations'][0]['shared_interests_count']} shared interests")
                else:
                    print(f"   ℹ️  {data.get('message', 'No recommendations')}")
                    
            else:
                print(f"❌ Failed to add user: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Error: {e}")
    
    print("\n" + "=" * 60)
    print("🎉 Dynamic recommendation test completed!")
    print("\nExpected behavior:")
    print("• Users 1-2: Should get 0-1 recommendations (small database)")
    print("• Users 3-6: Should get 2-5 recommendations (small database)")
    print("• Users 7+: Should get up to 5 recommendations (small database)")
    print("• Users 11+: Should get up to 15 recommendations (large database)")

def test_large_database_behavior():
    """Test behavior with more than 10 users"""
    print("\n\n🔬 Testing Large Database Behavior (>10 users)")
    print("=" * 60)
    
    # Add more users to test large database behavior
    for i in range(6, 12):  # Add users 6-11
        user = {
            "user_id": f"test-user-{i}-{datetime.now().strftime('%H%M%S')}",
            "job_title": f"Engineer {i}",
            "company": f"Company{i}",
            "city": "Hyderabad",
            "country": "India",
            "bio": f"Professional with {i} years of experience",
            "skills": ["Python", "JavaScript", "React", "Machine Learning"],
            "interests": ["AI/ML", "Web Development", "Data Science"],
            "education": "B.Tech",
            "is_public": True,
            "last_active": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        print(f"\n📤 Adding user {i}...")
        
        try:
            response = requests.post(
                f"{BASE_URL}/generate-recommendations",
                json=user,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Database size: {data.get('database_size')} | Strategy: {data.get('recommendation_strategy')} | Recommendations: {data['total_recommendations']}")
                
                # Check if we've switched to large database mode
                if data.get('database_size', 0) > 10:
                    print(f"🎯 Large database mode activated! Should recommend up to 15 users.")
                    break
                    
        except Exception as e:
            print(f"❌ Error: {e}")

if __name__ == "__main__":
    # Check if server is running
    try:
        response = requests.get(BASE_URL, timeout=5)
        if response.status_code != 200:
            print(f"❌ Server not responding at {BASE_URL}")
            exit(1)
    except Exception as e:
        print(f"❌ Cannot connect to server at {BASE_URL}")
        print("   Make sure FastAPI server is running: python main.py")
        exit(1)
    
    print("✅ Server is running, starting tests...")
    
    # Run tests
    test_dynamic_recommendations()
    test_large_database_behavior()
    
    print("\n🏁 All tests completed!")
    print("💡 Check the console output to see the dynamic recommendation behavior in action.")
