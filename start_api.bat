@echo off
echo 🚀 Starting GraphRAG Recommendation API...
echo.
echo 📍 Server will be available at: http://localhost:8000
echo 📚 API Documentation: http://localhost:8000/docs
echo 🔍 Health Check: http://localhost:8000/health
echo.
echo 💡 Press Ctrl+C to stop the server
echo ================================================
echo.

REM Activate virtual environment if it exists
if exist "venv\Scripts\activate.bat" (
    echo ✅ Activating virtual environment...
    call venv\Scripts\activate.bat
)

REM Start the FastAPI server
python main.py

pause
