@echo off
echo Starting Job Application Assistant Frontend...
echo.

REM Activate virtual environment
call venv_fresh\Scripts\activate

REM Navigate to frontend directory
cd frontend

REM Start Streamlit
echo.
echo Frontend will open in your browser automatically
echo Usually at: http://localhost:8501
echo.
echo Press CTRL+C to stop the server
echo.

streamlit run streamlit_app.py
