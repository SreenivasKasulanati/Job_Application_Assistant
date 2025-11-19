@echo off
echo ====================================================================
echo   Job Application Assistant - Startup Script
echo ====================================================================
echo.
echo Starting both Backend and Frontend servers...
echo.
echo This will open TWO new windows:
echo   1. Backend (FastAPI) - http://localhost:8000
echo   2. Frontend (Streamlit) - http://localhost:8501
echo.
echo To stop the servers, close both windows or press CTRL+C in each.
echo.
echo ====================================================================
echo.

REM Set environment variables for cache paths to avoid Windows path issues
set SENTENCE_TRANSFORMERS_HOME=%USERPROFILE%\.cache\sentence_transformers
set TRANSFORMERS_CACHE=%USERPROFILE%\.cache\transformers
set HF_HOME=%USERPROFILE%\.cache\huggingface

REM Get the current directory
set PROJECT_DIR=%CD%

REM Start Backend in a new window
echo [1/2] Starting Backend Server...
start "Job Assistant - Backend" cmd /k "cd /d "%PROJECT_DIR%" && call venv_fresh\Scripts\activate && cd backend && echo Backend starting on http://localhost:8000 && echo API docs at http://localhost:8000/docs && echo. && python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"

REM Wait a moment for backend to initialize
timeout /t 3 /nobreak >nul

REM Start Frontend in a new window
echo [2/2] Starting Frontend Server...
start "Job Assistant - Frontend" cmd /k "cd /d "%PROJECT_DIR%" && call venv_fresh\Scripts\activate && cd frontend && echo Frontend starting... && echo Will open at http://localhost:8501 && echo. && streamlit run streamlit_app.py"

echo.
echo ====================================================================
echo Both servers are starting in separate windows!
echo.
echo Backend:  http://localhost:8000
echo Frontend: http://localhost:8501 (will open in browser)
echo.
echo You can close this window now.
echo ====================================================================
echo.
pause
