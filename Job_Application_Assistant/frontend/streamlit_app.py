import streamlit as st
import requests
import os
from pathlib import Path

# Configure page
st.set_page_config(
    page_title="Job Application Assistant",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)

# API endpoint
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000/api")

# Initialize session state
if "backend_url" not in st.session_state:
    st.session_state.backend_url = BACKEND_URL


def check_backend_connection():
    """Check if backend is accessible"""
    try:
        response = requests.get(BACKEND_URL.replace("/api", "/health"), timeout=2)
        return response.status_code == 200
    except:
        return False


def check_api_keys():
    """Check if API keys are configured"""
    try:
        # Try to get preferences - if it fails, keys might not be set
        response = requests.get(f"{BACKEND_URL}/preferences", timeout=2)
        # Even if preferences don't exist, the endpoint should return 404, not 500
        return response.status_code in [200, 404]
    except:
        return False


# Main page
st.title("💼 Job Application Assistant")
st.markdown("""
Welcome to the **Job Application Assistant** - your intelligent companion for job searching,
matching, and application tracking.

### Features:
- 🔍 **Smart Job Search**: Fetch jobs from multiple sources (JSearch, Adzuna)
- 🎯 **Intelligent Matching**: AI-powered semantic matching to find the best opportunities
- 📄 **Resume Customization**: Automatically customize resumes using Claude AI
- 📊 **Application Tracking**: Track your applications and their status
- 📈 **Analytics Dashboard**: Visualize your job search progress

### Getting Started:
1. **Set Your Preferences** (⚙️ Preferences page)
2. **Fetch Jobs** (🔍 Job Search page)
3. **Review Matches** (📊 Job Matches page)
4. **Generate Resumes** (📄 Resume Generator page)
5. **Track Applications** (📈 Application Tracker page)

Use the sidebar to navigate between different sections.
""")

# System status
st.markdown("---")
st.subheader("System Status")

col1, col2 = st.columns(2)

with col1:
    if check_backend_connection():
        st.success("✅ Backend Connected")
    else:
        st.error("❌ Backend Not Connected")
        st.info(f"""
        The backend server is not running. Please start it with:
        ```bash
        cd backend
        python -m app.main
        ```
        Or:
        ```bash
        cd backend
        uvicorn app.main:app --reload
        ```
        """)

with col2:
    # Check if .env file exists in project root (one level up from frontend/)
    env_path = Path(__file__).parent.parent / ".env"
    if env_path.exists():
        st.success("✅ Configuration File Found")
    else:
        st.warning("⚠️ .env file not found")
        st.info("""
        Please create a `.env` file in the project root with your API keys.
        See `.env.example` for the required format.
        """)

# Quick links
st.markdown("---")
st.subheader("Quick Links")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("### 📋 [Setup Guide](https://github.com)")
    st.markdown("Learn how to configure API keys and get started")

with col2:
    st.markdown("### 📖 [Documentation](https://github.com)")
    st.markdown("Detailed documentation for all features")

with col3:
    st.markdown("### 🐛 [Report Issue](https://github.com)")
    st.markdown("Found a bug? Let us know!")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center'>
    <p>Built with ❤️ using FastAPI, Streamlit, and Claude AI</p>
</div>
""", unsafe_allow_html=True)
