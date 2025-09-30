from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
import uvicorn
from typing import Dict

from models import UserModel, RecommendationResponse, HealthResponse, GraphStatsResponse
from recommendation_service import RecommendationService

# Initialize FastAPI app
app = FastAPI(
    title="GraphRAG Recommendation API",
    description="FastAPI service for generating user recommendations using Neo4j GraphRAG",
    version="1.0.0"
)

# Add CORS middleware to allow Next.js frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://network.local.gaimeconference.ai:3000", "http://127.0.0.1:3000"],  # Next.js default ports
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize recommendation service
recommendation_service = None

@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    global recommendation_service
    try:
        recommendation_service = RecommendationService()
        print("🚀 FastAPI server started successfully")
        print("📊 Recommendation service initialized")
    except Exception as e:
        print(f"❌ Failed to initialize services: {e}")
        raise

@app.on_event("shutdown")
async def shutdown_event():
    """Clean up resources on shutdown"""
    global recommendation_service
    if recommendation_service:
        recommendation_service.close()
        print("🔌 Services shut down successfully")

@app.get("/", response_model=Dict[str, str])
async def root():
    """Root endpoint"""
    return {
        "message": "GraphRAG Recommendation API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs"
    }

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    try:
        # Check if recommendation service is available
        if not recommendation_service:
            raise HTTPException(status_code=503, detail="Recommendation service not initialized")
        
        # Get graph statistics
        stats = recommendation_service.get_graph_stats()
        
        if "error" in stats:
            return HealthResponse(
                status="unhealthy",
                timestamp=datetime.now().isoformat(),
                neo4j_connected=False
            )
        
        return HealthResponse(
            status="healthy",
            timestamp=datetime.now().isoformat(),
            neo4j_connected=True,
            graph_stats=GraphStatsResponse(**stats)
        )
        
    except Exception as e:
        return HealthResponse(
            status="unhealthy",
            timestamp=datetime.now().isoformat(),
            neo4j_connected=False
        )

@app.post("/generate-recommendations", response_model=RecommendationResponse)
async def generate_recommendations(user_data: UserModel):
    """
    Main endpoint: Generate recommendations for a new user
    
    This endpoint:
    1. Receives user data from Next.js
    2. Adds user to Neo4j graph
    3. Generates top 10 recommendations based on shared interests
    4. Returns recommendations back to Next.js
    """
    try:
        if not recommendation_service:
            raise HTTPException(status_code=503, detail="Recommendation service not available")
        
        print(f"📥 Received recommendation request for user: {user_data.user_id}")
        
        # Process user and generate recommendations
        result = recommendation_service.process_new_user_and_get_recommendations(
            user_data.dict()
        )
        
        if not result["success"]:
            raise HTTPException(status_code=500, detail=result.get("error", "Unknown error"))
        
        print(f"📤 Sending {result['total_recommendations']} recommendations back to Next.js")
        
        return RecommendationResponse(**result)
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error in generate_recommendations: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/graph-stats", response_model=GraphStatsResponse)
async def get_graph_stats():
    """Get current graph statistics"""
    try:
        if not recommendation_service:
            raise HTTPException(status_code=503, detail="Recommendation service not available")
        
        stats = recommendation_service.get_graph_stats()
        
        if "error" in stats:
            raise HTTPException(status_code=500, detail=stats["error"])
        
        return GraphStatsResponse(**stats)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/test-recommendation")
async def test_recommendation():
    """
    Test endpoint with sample data
    """
    sample_user = {
        "user_id": "test-user-" + datetime.now().strftime("%Y%m%d-%H%M%S"),
        "job_title": "Software Engineer",
        "company": "TestCorp",
        "city": "Test City",
        "country": "Test Country",
        "bio": "Test user for API testing",
        "avatar_url": "https://example.com/avatar.png",
        "skills": ["Python", "FastAPI", "Neo4j"],
        "education": "Computer Science",
        "interests": ["AI/ML", "Web Development", "Testing"],
        "is_public": True,
        "last_active": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    
    try:
        result = recommendation_service.process_new_user_and_get_recommendations(sample_user)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    print("🚀 Starting GraphRAG Recommendation API server...")
    print("📍 Server will be available at: http://localhost:8000")
    print("📚 API Documentation: http://localhost:8000/docs")
    print("🔍 Health Check: http://localhost:8000/health")
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
