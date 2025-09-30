#!/usr/bin/env python3
"""
Test script for the GraphRAG Recommendation API
"""
import requests
import json
from datetime import datetime

# API base URL
BASE_URL = "http://localhost:8000"

def test_health_check():
    """Test the health check endpoint"""
    print("🔍 Testing health check endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Health check passed: {data['status']}")
            if data.get('graph_stats'):
                stats = data['graph_stats']
                print(f"   📊 Graph stats: {stats['total_users']} users, {stats['total_skills']} skills")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False

def test_graph_stats():
    """Test the graph stats endpoint"""
    print("\n📊 Testing graph stats endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/graph-stats")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Graph stats retrieved:")
            print(f"   👥 Total users: {data['total_users']}")
            print(f"   🛠️  Total skills: {data['total_skills']}")
            print(f"   ❤️  Total interests: {data['total_interests']}")
            print(f"   🏢 Total companies: {data['total_companies']}")
            return True
        else:
            print(f"❌ Graph stats failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Graph stats error: {e}")
        return False

def test_recommendation_generation():
    """Test the recommendation generation endpoint"""
    print("\n🎯 Testing recommendation generation...")
    
    # Sample user data that matches your existing data format
    test_user = {
        "user_id": f"test-user-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
        "job_title": "Full Stack Developer",
        "company": "Tech Innovations",
        "city": "Mumbai",
        "country": "India",
        "bio": "Passionate full-stack developer with expertise in modern web technologies and AI/ML.",
        "avatar_url": "https://example.com/avatar.png",
        "skills": ["Web Development", "JavaScript", "React", "Python", "AI/ML"],
        "education": "B Tech Computer Science",
        "linkedin_url": "https://linkedin.com/in/testuser",
        "twitter_url": None,
        "website_url": None,
        "interests": ["AI/ML", "Web Development", "Mobile Apps", "Computer Vision"],
        "is_public": True,
        "last_active": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/generate-recommendations",
            json=test_user,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Recommendations generated successfully!")
            print(f"   👤 User ID: {data['user_id']}")
            print(f"   📊 Total recommendations: {data['total_recommendations']}")
            print(f"   ⏰ Generated at: {data['timestamp']}")
            
            if data['recommendations']:
                print(f"   🎯 Top recommendation:")
                top_rec = data['recommendations'][0]
                print(f"      - User: {top_rec['user_id']}")
                print(f"      - Job: {top_rec.get('job_title', 'N/A')} at {top_rec.get('company', 'N/A')}")
                print(f"      - Shared interests: {top_rec['shared_interests_count']}")
                print(f"      - Interests: {', '.join(top_rec['interests'][:3])}...")
            else:
                print(f"   ℹ️  No recommendations found (this is normal for new graphs)")
            
            return True
        else:
            print(f"❌ Recommendation generation failed: {response.status_code}")
            try:
                error_data = response.json()
                print(f"   Error: {error_data}")
            except:
                print(f"   Raw response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Recommendation generation error: {e}")
        return False

def test_sample_endpoint():
    """Test the sample test endpoint"""
    print("\n🧪 Testing sample endpoint...")
    try:
        response = requests.post(f"{BASE_URL}/test-recommendation")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Sample test passed!")
            print(f"   👤 Test user: {data['user_id']}")
            print(f"   📊 Recommendations: {data['total_recommendations']}")
            return True
        else:
            print(f"❌ Sample test failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Sample test error: {e}")
        return False

def main():
    print("🧪 GraphRAG Recommendation API Test Suite")
    print("=" * 50)
    
    # Check if server is running
    try:
        response = requests.get(BASE_URL, timeout=5)
        if response.status_code != 200:
            print(f"❌ Server not responding properly at {BASE_URL}")
            return
    except Exception as e:
        print(f"❌ Cannot connect to server at {BASE_URL}")
        print(f"   Make sure the FastAPI server is running: python main.py")
        return
    
    print(f"✅ Server is running at {BASE_URL}")
    
    # Run tests
    tests = [
        test_health_check,
        test_graph_stats,
        test_sample_endpoint,
        test_recommendation_generation
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
    
    print("\n" + "=" * 50)
    print(f"🏁 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Your API is working correctly.")
    else:
        print("⚠️  Some tests failed. Check the output above for details.")

if __name__ == "__main__":
    main()
