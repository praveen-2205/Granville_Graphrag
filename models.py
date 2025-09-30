from pydantic import BaseModel, Field
from typing import List, Dict, Optional
from datetime import datetime

class UserModel(BaseModel):
    """
    Pydantic model for user data input
    """
    idx: Optional[int] = None
    id: Optional[str] = None
    user_id: str = Field(..., description="Unique user identifier")
    job_title: str = Field(..., description="User's job title")
    company: str = Field(..., description="User's company")
    city: str = Field(..., description="User's city")
    country: str = Field(..., description="User's country")
    bio: str = Field(..., description="User's bio/description")
    avatar_url: Optional[str] = Field(None, description="URL to user's avatar")
    skills: List[str] = Field(..., description="List of user's skills")
    education: str = Field(..., description="User's education background")
    linkedin_url: Optional[str] = Field(None, description="LinkedIn profile URL")
    twitter_url: Optional[str] = Field(None, description="Twitter profile URL")
    website_url: Optional[str] = Field(None, description="Personal website URL")
    interests: List[str] = Field(..., description="List of user's interests")
    is_public: bool = Field(True, description="Whether profile is public")
    last_active: str = Field(..., description="Last active timestamp")
    created_at: Optional[str] = Field(None, description="Account creation timestamp")
    updated_at: Optional[str] = Field(None, description="Last update timestamp")

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "75b2cd37-6fa4-4f15-8a8d-b9241c15d1d9",
                "job_title": "QA Engineer",
                "company": "NeuralCore",
                "city": "Kampala",
                "country": "Canada",
                "bio": "I am passionate about Mobile Apps and have experience in React.",
                "avatar_url": "https://avatars.example.com/0.png",
                "skills": ["Machine Learning", "NLP", "Data Engineering", "Python"],
                "education": "MBA Technology",
                "linkedin_url": None,
                "twitter_url": "https://twitter.com/user0",
                "website_url": None,
                "interests": ["Mobile Apps", "Gaming", "AI/ML"],
                "is_public": True,
                "last_active": "2025-08-23 12:19:32",
                "created_at": "2025-03-02 08:19:01",
                "updated_at": "2025-04-24 09:25:45"
            }
        }

class RecommendedUser(BaseModel):
    """
    Model for a single recommended user
    """
    user_id: str
    bio: Optional[str]
    education: Optional[str]
    avatar_url: Optional[str]
    is_public: bool
    city: Optional[str]
    job_title: Optional[str]
    company: Optional[str]
    country: Optional[str]
    skills: List[str]
    interests: List[str]
    shared_interests_count: int

class RecommendationResponse(BaseModel):
    """
    Response model for recommendation API
    """
    success: bool
    user_id: str
    recommendations: List[RecommendedUser]
    total_recommendations: int
    timestamp: str
    database_size: Optional[int] = None
    recommendation_strategy: Optional[str] = None
    message: Optional[str] = None
    error: Optional[str] = None

class GraphStatsResponse(BaseModel):
    """
    Response model for graph statistics
    """
    total_users: int
    total_skills: int
    total_interests: int
    total_companies: int

class HealthResponse(BaseModel):
    """
    Health check response model
    """
    status: str
    timestamp: str
    neo4j_connected: bool
    graph_stats: Optional[GraphStatsResponse] = None
