import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from project root
# Get the path to the project root (two levels up from this file)
ROOT_DIR = Path(__file__).parent.parent.parent
ENV_PATH = ROOT_DIR / '.env'

# Load .env file from project root
load_dotenv(dotenv_path=ENV_PATH)

# Compute default database path - use absolute path without encoding
DEFAULT_DB_PATH = str(ROOT_DIR / "data" / "application.db")


class Settings:
    # API Keys
    RAPIDAPI_KEY: str = os.getenv("RAPIDAPI_KEY", "")
    ADZUNA_APP_ID: str = os.getenv("ADZUNA_APP_ID", "")
    ADZUNA_API_KEY: str = os.getenv("ADZUNA_API_KEY", "")
    ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")

    # Database - Use encoded path directly to avoid Windows path issues
    DATABASE_URL: str = f"sqlite:///{DEFAULT_DB_PATH}"

    # Backend settings
    BACKEND_HOST: str = os.getenv("BACKEND_HOST", "localhost")
    BACKEND_PORT: int = int(os.getenv("BACKEND_PORT", "8000"))

    # Application settings
    MAX_JOBS_PER_FETCH: int = int(os.getenv("MAX_JOBS_PER_FETCH", "100"))
    DEFAULT_JOBS_PER_DAY: int = int(os.getenv("DEFAULT_JOBS_PER_DAY", "50"))
    DEFAULT_RESUMES_TO_GENERATE: int = int(os.getenv("DEFAULT_RESUMES_TO_GENERATE", "15"))

    # Paths
    GENERATED_RESUMES_PATH: str = str(ROOT_DIR / "data" / "generated_resumes")
    LOGS_PATH: str = str(ROOT_DIR / "logs")

    # Sentence transformers model
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"

    @classmethod
    def validate_api_keys(cls):
        """Check if required API keys are set"""
        missing_keys = []
        if not cls.RAPIDAPI_KEY:
            missing_keys.append("RAPIDAPI_KEY")
        if not cls.ADZUNA_APP_ID:
            missing_keys.append("ADZUNA_APP_ID")
        if not cls.ADZUNA_API_KEY:
            missing_keys.append("ADZUNA_API_KEY")
        if not cls.ANTHROPIC_API_KEY:
            missing_keys.append("ANTHROPIC_API_KEY")
        return missing_keys


settings = Settings()
