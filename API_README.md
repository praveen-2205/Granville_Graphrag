# GraphRAG Recommendation API

A FastAPI service that generates user recommendations using Neo4j GraphRAG technology.

## 🚀 Quick Start

### 1. Install Dependencies
```bash
# Activate virtual environment (if using one)
venv\Scripts\activate  # Windows
# or
source venv/bin/activate  # Linux/Mac

# Install required packages
pip install -r requirement.txt
```

### 2. Start the API Server
```bash
# Option 1: Use the startup script
python start_api.py

# Option 2: Use the batch file (Windows)
start_api.bat

# Option 3: Direct command
python main.py
```

### 3. Verify the API is Working
```bash
# Run the test suite
python test_api.py
```

## 📡 API Endpoints

### Main Endpoint
- **POST** `/generate-recommendations`
  - **Purpose**: Generate recommendations for a new user
  - **Input**: User data (JSON)
  - **Output**: Top 10 recommended users based on shared interests

### Health & Monitoring
- **GET** `/health` - Health check and system status
- **GET** `/graph-stats` - Neo4j graph statistics
- **GET** `/` - API information

### Testing
- **POST** `/test-recommendation` - Test endpoint with sample data

## 🔗 Integration with Next.js

### Next.js API Route Example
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
          generated_at: recommendations.timestamp,
          total_count: recommendations.total_recommendations
        }])
      
      // 4. Return to frontend
      res.status(200).json({
        success: true,
        user: userData,
        recommendations: recommendations.recommendations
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
  try {
    const response = await fetch('/api/users/submit', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(userData)
    })
    
    const result = await response.json()
    
    if (result.success) {
      setRecommendations(result.recommendations)
    }
  } catch (error) {
    console.error('Error:', error)
  }
}
```

## 📊 Data Flow

```
Frontend Submit → Next.js API → Supabase Store → FastAPI → Neo4j → Recommendations → Next.js → Frontend
```

1. **User submits form** in frontend
2. **Next.js API route** receives data
3. **Store user in Supabase** database
4. **Send data to FastAPI** endpoint
5. **FastAPI processes** user through recommendation engine
6. **Neo4j generates** graph-based recommendations
7. **FastAPI returns** top 10 matches to Next.js
8. **Next.js stores** recommendations in Supabase
9. **Frontend displays** recommendations to user

## 🔧 Configuration

### Environment Variables (Optional)
Create a `.env` file for configuration:
```env
NEO4J_URI=neo4j+s://your-instance.databases.neo4j.io
NEO4J_USER=neo4j
NEO4J_PASSWORD=your-password
FASTAPI_HOST=0.0.0.0
FASTAPI_PORT=8000
```

### Neo4j Connection
The API uses the existing Neo4j connection details from your `recommendation_engine.py`:
- URI: `neo4j+s://6fb53925.databases.neo4j.io`
- Auth: Configured in `recommendation_service.py`

## 🧪 Testing

### Automated Tests
```bash
python test_api.py
```

### Manual Testing
1. **Health Check**: Visit `http://localhost:8000/health`
2. **API Documentation**: Visit `http://localhost:8000/docs`
3. **Interactive Testing**: Use the Swagger UI at `/docs`

### Sample Request
```bash
curl -X POST "http://localhost:8000/generate-recommendations" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "test-123",
    "job_title": "Software Engineer",
    "company": "TechCorp",
    "city": "San Francisco",
    "country": "USA",
    "bio": "Passionate about AI and web development",
    "skills": ["Python", "JavaScript", "React"],
    "interests": ["AI/ML", "Web Development", "Open Source"],
    "education": "Computer Science",
    "is_public": true,
    "last_active": "2025-01-01 12:00:00"
  }'
```

## 📁 File Structure

```
├── main.py                    # FastAPI application
├── recommendation_service.py  # Core recommendation logic
├── models.py                 # Pydantic data models
├── start_api.py              # Startup script
├── start_api.bat             # Windows batch file
├── test_api.py               # Test suite
├── requirement.txt           # Dependencies
└── API_README.md            # This file
```

## 🚨 Troubleshooting

### Common Issues

1. **Neo4j Connection Failed**
   - Check your internet connection
   - Verify Neo4j credentials in `recommendation_service.py`
   - Ensure Neo4j instance is running

2. **Port 8000 Already in Use**
   - Change port in `main.py`: `uvicorn.run(..., port=8001)`
   - Or kill existing process using port 8000

3. **Import Errors**
   - Ensure all dependencies are installed: `pip install -r requirement.txt`
   - Activate virtual environment if using one

4. **CORS Issues with Next.js**
   - CORS is configured for `localhost:3000`
   - Update `main.py` if using different ports

### Logs and Debugging
- FastAPI logs appear in the console
- Check `/health` endpoint for system status
- Use `/docs` for interactive API testing

## 🎯 Next Steps

1. **Start the FastAPI server**: `python main.py`
2. **Test the API**: `python test_api.py`
3. **Integrate with Next.js**: Use the provided code examples
4. **Deploy to production**: Consider Docker, environment variables, etc.

## 📞 Support

If you encounter issues:
1. Check the console logs
2. Visit `/health` endpoint
3. Run the test suite
4. Check Neo4j connection status
