from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging
import os
from pathlib import Path

# Set sentence transformers cache to avoid Windows path issues
# This MUST be set before importing any sentence_transformers code
cache_dir = Path.home() / ".cache" / "sentence_transformers"
cache_dir.mkdir(parents=True, exist_ok=True)
os.environ['SENTENCE_TRANSFORMERS_HOME'] = str(cache_dir)
os.environ['TRANSFORMERS_CACHE'] = str(cache_dir.parent / "transformers")
os.environ['HF_HOME'] = str(cache_dir.parent / "huggingface")

from .database import init_db
from .api import router
from .config import settings

# Configure logging
logs_path = Path(settings.LOGS_PATH)
logs_path.mkdir(parents=True, exist_ok=True)
log_file = logs_path / 'app.log'

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(str(log_file)),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Job Application Assistant API",
    description="Backend API for Job Application Assistant with intelligent matching and resume customization",
    version="1.0.0"
)

# Add CORS middleware for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router, prefix="/api")


@app.on_event("startup")
async def startup_event():
    """Initialize database and check configuration on startup"""
    logger.info("Starting Job Application Assistant API...")

    # Initialize database
    init_db()
    logger.info("Database initialized")

    # Ensure required directories exist
    generated_resumes_path = Path(settings.GENERATED_RESUMES_PATH)
    generated_resumes_path.mkdir(parents=True, exist_ok=True)
    logger.info(f"Generated resumes path: {generated_resumes_path}")

    # Check API keys (log warnings if missing)
    missing_keys = settings.validate_api_keys()
    if missing_keys:
        logger.warning(f"Missing API keys: {', '.join(missing_keys)}")
        logger.warning("Some features may not work without API keys. Please configure them in .env file")
    else:
        logger.info("All API keys configured")

    logger.info("API is ready!")


@app.get("/")
def root():
    """Root endpoint"""
    return {
        "message": "Job Application Assistant API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.BACKEND_HOST,
        port=settings.BACKEND_PORT,
        reload=True
    )
