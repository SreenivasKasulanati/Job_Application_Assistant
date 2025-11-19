@echo off
echo Starting Job Application Assistant Backend...
echo.

REM Set environment variables for cache paths to avoid Windows path issues
set SENTENCE_TRANSFORMERS_HOME=%USERPROFILE%\.cache\sentence_transformers
set TRANSFORMERS_CACHE=%USERPROFILE%\.cache\transformers
set HF_HOME=%USERPROFILE%\.cache\huggingface

REM Activate virtual environment
call venv_fresh\Scripts\activate

REM Navigate to backend directory
cd backend

REM Start uvicorn server
echo.
echo Backend will be available at: http://localhost:8000
echo API documentation at: http://localhost:8000/docs
echo.
echo Press CTRL+C to stop the server
echo.

python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
