# GraphRAG Recommendation System

A comprehensive recommendation engine using Neo4j GraphRAG technology with FastAPI backend integration. This system generates intelligent user recommendations based on shared interests, skills, and professional connections.

## 🚀 Features

- **Dynamic Recommendation Engine**: Adapts recommendation count based on database size
- **FastAPI Backend**: RESTful API for seamless integration with Next.js
- **Neo4j Graph Database**: Advanced graph-based matching algorithms  
- **Multi-factor Matching**: Recommendations based on interests, skills, job titles, and companies
- **Fallback System**: Ensures meaningful recommendations even with limited data
- **Real-time Processing**: Instant recommendations for new user submissions

## 📋 System Requirements

- Python 3.8+
- Neo4j Database (Cloud or Local)
- Virtual Environment (Recommended)

## 🛠️ Installation & Setup

### Step 1: Clone and Navigate
```bash
git clone <repository-url>
cd Granville_Graphrag
```

### Step 2: Create Virtual Environment
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirement.txt
```

### Step 4: Configure Neo4j Connection
Update the Neo4j credentials in `recommendation_service.py`:
```python
# Lines 14-15 in recommendation_service.py
self.URI = "neo4j+s://your-instance.databases.neo4j.io"
self.AUTH = ("neo4j", "your-password")
```

### Step 5: Start the FastAPI Server
```bash
# Option 1: Use startup script
python start_api.py

# Option 2: Use batch file (Windows)
start_api.bat

# Option 3: Direct command
python main.py
```

### Step 6: Verify Installation
```bash
# Run comprehensive tests
python test_api.py

# Test dynamic recommendations
python test_dynamic_recommendations.py
```

## 🌐 API Endpoints

### Main Recommendation Endpoint
```http
POST /generate-recommendations
Content-Type: application/json

{
  "user_id": "unique-user-id",
  "job_title": "Software Engineer",
  "company": "TechCorp",
  "city": "Mumbai",
  "country": "India",
  "bio": "Passionate developer...",
  "skills": ["Python", "JavaScript", "React"],
  "interests": ["AI/ML", "Web Development"],
  "education": "B.Tech Computer Science",
  "is_public": true,
  "last_active": "2025-01-01 12:00:00"
}
```

**Response:**
```json
{
  "success": true,
  "user_id": "unique-user-id",
  "recommendations": [...],
  "total_recommendations": 5,
  "database_size": 8,
  "recommendation_strategy": "small_database",
  "timestamp": "2025-01-01T12:00:00"
}
```

### Health & Monitoring
- `GET /health` - System health check
- `GET /graph-stats` - Neo4j database statistics  
- `GET /` - API information

### Testing Endpoints
- `POST /test-recommendation` - Test with sample data

## 🎯 Dynamic Recommendation Logic

The system automatically adjusts recommendation counts based on database size:

| Database Size | Recommendations | Strategy |
|---------------|----------------|----------|
| ≤10 users | Up to 5 users | Small Database Mode |
| >10 users | Up to 15 users | Large Database Mode |

### Matching Algorithm Priority:
1. **Primary**: Shared interests matching
2. **Fallback**: Multi-factor scoring:
   - Shared skills (×2 weight)
   - Same company (+2 points)
   - Same job title (+1 point)  
   - Same location (+1 point)

## 🔗 Next.js Integration

### Sample Next.js API Route
```typescript
// pages/api/users/submit.ts
export default async function handler(req, res) {
  if (req.method === 'POST') {
    try {
      // 1. Store user in Supabase
      const { data: userData, error: userError } = await supabase
        .from('users')
        .insert([req.body])
        .select()
        .single()
      
      if (userError) throw userError
      
      // 2. Get recommendations from FastAPI
      const fastApiResponse = await fetch('http://localhost:8000/generate-recommendations', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(req.body)
      })
      
      const recommendations = await fastApiResponse.json()
      
      // 3. Store recommendations in Supabase
      const { data: recData, error: recError } = await supabase
        .from('user_recommendations')
        .insert([{
          user_id: userData.user_id,
          recommendations: recommendations.recommendations,
          total_count: recommendations.total_recommendations,
          strategy: recommendations.recommendation_strategy,
          generated_at: recommendations.timestamp
        }])
      
      // 4. Return to frontend
      res.status(200).json({
        success: true,
        user: userData,
        recommendations: recommendations.recommendations,
        total_recommendations: recommendations.total_recommendations
      })
      
    } catch (error) {
      res.status(500).json({ error: error.message })
    }
  }
}
```

### Frontend Usage
```typescript
const handleSubmit = async (userData) => {
  setLoading(true)
  try {
    const response = await fetch('/api/users/submit', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(userData)
    })
    
    const result = await response.json()
    
    if (result.success) {
      setRecommendations(result.recommendations)
      setMessage(`Found ${result.total_recommendations} recommendations!`)
    }
  } catch (error) {
    setError('Failed to generate recommendations')
  } finally {
    setLoading(false)
  }
}
```

## 🗄️ Database Setup

### Populate Database with Existing Data
```bash
# Load existing users from a.json into Neo4j
python populate_database.py
```

### Supabase Schema (Recommended)
```sql
-- Users table
CREATE TABLE users (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id VARCHAR UNIQUE NOT NULL,
  job_title VARCHAR,
  company VARCHAR,
  city VARCHAR,
  country VARCHAR,
  bio TEXT,
  skills JSONB,
  interests JSONB,
  education VARCHAR,
  is_public BOOLEAN DEFAULT true,
  created_at TIMESTAMP DEFAULT NOW()
);

-- Recommendations table
CREATE TABLE user_recommendations (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id VARCHAR REFERENCES users(user_id),
  recommendations JSONB,
  total_count INTEGER,
  strategy VARCHAR,
  generated_at TIMESTAMP,
  created_at TIMESTAMP DEFAULT NOW()
);
```

## 🧪 Testing

### Run All Tests
```bash
# Basic API functionality
python test_api.py

# Dynamic recommendation behavior
python test_dynamic_recommendations.py

# Manual testing via browser
# Visit: http://localhost:8000/docs
```

### Expected Test Results
- ✅ Health check passes
- ✅ Neo4j connection successful
- ✅ Dynamic recommendations based on database size
- ✅ Fallback recommendations when needed
- ✅ Proper error handling

## 🚨 Troubleshooting

### Common Issues

**1. Neo4j Connection Failed**
```bash
# Check credentials in recommendation_service.py
# Verify Neo4j instance is running
# Test connection: python -c "from recommendation_service import RecommendationService; RecommendationService()"
```

**2. Port 8000 Already in Use**
```bash
# Kill existing process
netstat -ano | findstr :8000
taskkill /PID <process_id> /F

# Or change port in main.py
uvicorn.run("main:app", port=8001)
```

**3. Import Errors**
```bash
# Ensure virtual environment is activated
# Reinstall dependencies
pip install -r requirement.txt --force-reinstall
```

**4. No Recommendations Returned**
```bash
# Populate database first
python populate_database.py

# Check database stats
curl http://localhost:8000/graph-stats
```

## 📁 Project Structure

```
Granville_Graphrag/
├── main.py                    # FastAPI application
├── recommendation_service.py  # Core recommendation logic
├── models.py                 # Pydantic data models
├── recommendation_engine.py  # Original file-based engine
├── populate_database.py      # Database population script
├── test_api.py              # Basic API tests
├── test_dynamic_recommendations.py  # Dynamic behavior tests
├── start_api.py             # Startup script
├── start_api.bat            # Windows batch file
├── requirement.txt          # Python dependencies
├── a.json                   # Sample user data
└── README.md               # This file
```

## 🔧 Configuration

### Environment Variables (Optional)
Create `.env` file:
```env
NEO4J_URI=neo4j+s://your-instance.databases.neo4j.io
NEO4J_USER=neo4j
NEO4J_PASSWORD=your-password
FASTAPI_HOST=0.0.0.0
FASTAPI_PORT=8000
CORS_ORIGINS=http://localhost:3000,http://network.local.gaimeconference.ai:3000
```

### CORS Configuration
Update allowed origins in `main.py`:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://your-domain.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## 📊 Performance & Scaling

### Optimization Tips
- Use connection pooling for high traffic
- Implement caching for frequent queries
- Monitor Neo4j query performance
- Consider read replicas for large datasets

### Monitoring
- Check `/health` endpoint regularly
- Monitor `/graph-stats` for database growth
- Log recommendation response times
- Track recommendation quality metrics

## 🚀 Deployment

### Development
```bash
python main.py
# Server runs on http://localhost:8000
```

### Production (Docker)
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirement.txt .
RUN pip install -r requirement.txt
COPY . .
EXPOSE 8000
CMD ["python", "main.py"]
```

### Production (Manual)
```bash
# Install production ASGI server
pip install gunicorn

# Run with Gunicorn
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

## 📞 Support

### Quick Checks
1. Verify server is running: `curl http://localhost:8000/health`
2. Check Neo4j connection: Visit `/health` endpoint
3. Test recommendations: `python test_api.py`
4. View API docs: `http://localhost:8000/docs`

### Getting Help
- Check console logs for detailed error messages
- Verify all dependencies are installed
- Ensure Neo4j credentials are correct
- Test with sample data first

---

## 🎉 Quick Start Summary

```bash
# 1. Setup
git clone <repo> && cd Granville_Graphrag
python -m venv venv && venv\Scripts\activate
pip install -r requirement.txt

# 2. Configure Neo4j credentials in recommendation_service.py

# 3. Start server
python main.py

# 4. Test
python test_api.py

# 5. Integrate with Next.js using provided examples
```

**Your GraphRAG Recommendation System is now ready for production use! 🚀**
# Real-Time Graph Recommendation Engine

This project is a real-time recommendation system that suggests user connections based on shared professional and personal attributes. It leverages the power of graph databases with Neo4j and is designed to eventually integrate GraphRAG for advanced, context-aware recommendations.

The system continuously monitors an input JSON file (`a.json`) for new user profiles. When a new user is added, the engine adds them to the Neo4j knowledge graph and immediately generates a prioritized list of recommended connections in an output file (`b.json`).

## Architecture Overview

The system operates on a real-time, event-driven architecture. A Python listener script monitors the input file, and upon detecting a new user, it orchestrates the process of updating the graph, querying for recommendations, and generating the output.

## File Structure

For better organization, all data files should be placed in a `data` subdirectory.

```
/recommendation-project/
│
├── data/
│   ├── a.json         # Input file with all user profiles (continuously updated)
│   └── b.json         # Output file with prioritized recommendations (regenerated for each new user)
│
├── recommendation_engine.py # The main Python script that runs the service
├── requirements.txt         # A list of all required Python libraries
├── .gitignore               # To exclude unnecessary files from Git
└── README.md                # This file
```

## Requirements

### Software

* **Neo4j Desktop**: The graph database environment.
* **Python**: Version 3.8 or newer.

### Python Libraries

All required libraries are listed in the `requirements.txt` file.
* `neo4j`: The official Neo4j database driver.
* `watchdog`: For monitoring file system events in real-time.
* `graphrag`: The core library for graph-based RAG (used conceptually for now).

## Setup and Installation

Follow these steps to get the project running on a new machine.

### 1. Clone the Repository

First, get the project files from GitHub.

```bash
git clone <your-repository-url>
cd recommendation-project
```

### 2. Create `requirements.txt` and `.gitignore`

Create the following two files in the main project directory.

**`requirements.txt`:**

```
neo4j
watchdog
graphrag
```

**`.gitignore`:**

```
# Python
__pycache__/
*.pyc
venv/
.env

# IDE
.idea/
.vscode/
```

### 3. Set Up Neo4j

1. **Install Neo4j Desktop** from the official website.
2. **Create a New Instance**: Launch the application, click **"Create instance"**, and create a new "Local DBMS".
3. **Name and Password**: Name the instance (e.g., `graphrag-db`) and set a secure password. **You will need this password.**
4. **Start the Database**: Click the **"Start"** button next to your new instance.

### 4. Set Up Python Environment

It's a best practice to use a virtual environment to manage project dependencies.

1. **Create a Virtual Environment**:
   ```bash
   python -m venv venv
   ```

2. **Activate the Environment**:
   * On Windows (Command Prompt): `venv\Scripts\activate`
   * On Mac/Linux (bash): `source venv/bin/activate`

3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

### 5. Configure the Script

Open the `recommendation_engine.py` script and update the database credentials to match the password you set in Neo4j Desktop.

```python
# --- Database Connection Details ---
URI = "bolt://localhost:7687"
AUTH = ("neo4j", "your_password_here") # <-- UPDATE THIS PASSWORD
```

## How to Run

1. Make sure your Neo4j database instance is **running** in Neo4j Desktop.
2. Activate your Python virtual environment (`venv\Scripts\activate` or `source venv/bin/activate`).
3. Run the main script from your terminal:
   ```bash
   python recommendation_engine.py
   ```

The script will first perform an initial data load from `a.json` into Neo4j. After that, it will enter a listening state, printing `👂 Now watching for changes...`. The script is now running continuously.

To test it, add a new user object to the `data/a.json` file and save it. You will see the script process the new user in the terminal and a `b.json` file will be created or updated in the `data/` folder.

**To stop the script**, press `Ctrl+C` in the terminal.
