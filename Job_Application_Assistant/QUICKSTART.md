# Quick Start Guide

## Starting the Application

### Option 1: Start Everything (Recommended)
Double-click or run:
```bash
start_app.bat
```
This opens both Backend and Frontend in separate windows.

### Option 2: Stop Everything
Double-click or run:
```bash
stop_app.bat
```
This closes both Backend and Frontend servers.

### Option 3: Individual Control
- **Backend only**: `start_backend.bat`
- **Frontend only**: `start_frontend.bat`

## Access Points

Once started:
- **Frontend UI**: http://localhost:8501 (opens automatically in browser)
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## First Time Setup

1. Make sure you have created a `.env` file with your API keys (copy from `.env.example`)
2. Run `start_app.bat`
3. Wait for both servers to start (takes ~10-15 seconds)
4. Browser should open automatically to the frontend

## Troubleshooting

**Servers won't start?**
- Make sure virtual environment exists: `venv_fresh/`
- Check if ports 8000 or 8501 are already in use
- Run `stop_app.bat` first to clean up any stuck processes

**Frontend shows "Connection Error"?**
- Wait a few more seconds for backend to fully start
- Check backend window for any error messages
- Verify backend is running at http://localhost:8000/docs

**Want to see logs?**
- Check the terminal windows that opened
- Backend logs are in the "Job Assistant - Backend" window
- Frontend logs are in the "Job Assistant - Frontend" window

## Need More Help?

See the full [README.md](README.md) for detailed installation and usage instructions.
