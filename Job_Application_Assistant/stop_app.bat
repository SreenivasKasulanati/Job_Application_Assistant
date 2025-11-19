@echo off
echo ====================================================================
echo   Job Application Assistant - Stop Script
echo ====================================================================
echo.
echo Stopping Backend and Frontend servers...
echo.

REM Kill uvicorn (backend) processes
taskkill /FI "WINDOWTITLE eq Job Assistant - Backend*" /T /F >nul 2>&1
taskkill /IM uvicorn.exe /F >nul 2>&1

REM Kill streamlit (frontend) processes
taskkill /FI "WINDOWTITLE eq Job Assistant - Frontend*" /T /F >nul 2>&1
taskkill /IM streamlit.exe /F >nul 2>&1

REM Also kill any Python processes running these specific scripts
for /f "tokens=2" %%a in ('tasklist /FI "IMAGENAME eq python.exe" /FO LIST ^| find "PID:"') do (
    wmic process where "ProcessId=%%a AND CommandLine like '%%uvicorn%%'" delete >nul 2>&1
    wmic process where "ProcessId=%%a AND CommandLine like '%%streamlit%%'" delete >nul 2>&1
)

echo.
echo All servers stopped!
echo.
pause
