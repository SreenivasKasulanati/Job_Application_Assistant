import streamlit as st
import requests
import os
import time

st.set_page_config(page_title="Job Search", page_icon="🔍", layout="wide")

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000/api")

st.title("🔍 Job Search")
st.markdown("Fetch new jobs from multiple sources based on your preferences.")

# Check if preferences exist
def check_preferences():
    """Check if preferences are configured"""
    try:
        response = requests.get(f"{BACKEND_URL}/preferences")
        return response.status_code == 200
    except:
        return False


# Load preferences
def load_preferences():
    """Load current preferences"""
    try:
        response = requests.get(f"{BACKEND_URL}/preferences")
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        st.error(f"Error loading preferences: {e}")
        return None


# Fetch jobs
def fetch_jobs():
    """Trigger job fetching from backend"""
    try:
        response = requests.post(f"{BACKEND_URL}/fetch-jobs", timeout=60)
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"Error: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        st.error(f"Error fetching jobs: {e}")
        return None


# Check if preferences exist
if not check_preferences():
    st.warning("⚠️ Please configure your preferences first!")
    st.info("Go to the **⚙️ Preferences** page to set up your job search criteria.")
    st.stop()

# Load and display preferences summary
preferences = load_preferences()

if preferences:
    st.markdown("---")
    st.subheader("📋 Current Search Criteria")

    with st.expander("View Preferences Summary", expanded=False):
        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown("**Job Titles:**")
            for title in preferences.get("job_titles", [])[:5]:
                st.markdown(f"- {title}")
            if len(preferences.get("job_titles", [])) > 5:
                st.markdown(f"- ... and {len(preferences.get('job_titles', [])) - 5} more")

            st.markdown("**Experience Levels:**")
            for level in preferences.get("experience_level", []):
                st.markdown(f"- {level}")

        with col2:
            st.markdown("**Locations:**")
            for loc in preferences.get("locations", [])[:5]:
                st.markdown(f"- {loc}")
            if len(preferences.get("locations", [])) > 5:
                st.markdown(f"- ... and {len(preferences.get('locations', [])) - 5} more")

            st.markdown(f"**Remote:** {preferences.get('remote_preference', 'No')}")
            if preferences.get('requires_sponsorship'):
                st.markdown("**Requires Sponsorship:** ✅")

        with col3:
            st.markdown("**Must-Have Skills:**")
            for skill in preferences.get("must_have_keywords", [])[:5]:
                st.markdown(f"- {skill}")
            if len(preferences.get("must_have_keywords", [])) > 5:
                st.markdown(f"- ... and {len(preferences.get('must_have_keywords', [])) - 5} more")

            st.markdown(f"**Jobs per day:** {preferences.get('jobs_per_day', 50)}")

    st.markdown("---")

# Fetch jobs button
st.subheader("🚀 Start Job Search")

col1, col2, col3 = st.columns([2, 1, 2])

with col2:
    fetch_button = st.button(
        "🔍 Fetch New Jobs",
        type="primary",
        use_container_width=True,
        help="Fetch jobs from JSearch and Adzuna based on your preferences"
    )

if fetch_button:
    # Show progress
    progress_text = st.empty()
    progress_bar = st.progress(0)
    status_text = st.empty()

    # Simulate progress (since we can't get real-time updates from async backend)
    progress_text.markdown("### Fetching jobs...")

    progress_bar.progress(10)
    status_text.info("🔍 Connecting to JSearch API...")
    time.sleep(1)

    progress_bar.progress(30)
    status_text.info("🔍 Fetching jobs from JSearch...")
    time.sleep(1)

    progress_bar.progress(50)
    status_text.info("🅰️ Connecting to Adzuna API...")
    time.sleep(1)

    progress_bar.progress(70)
    status_text.info("🅰️ Fetching jobs from Adzuna...")

    # Actually fetch jobs
    result = fetch_jobs()

    if result:
        progress_bar.progress(85)
        status_text.info("🔄 Removing duplicates...")
        time.sleep(0.5)

        progress_bar.progress(95)
        status_text.info("🎯 Computing match scores...")
        time.sleep(0.5)

        progress_bar.progress(100)
        status_text.success("✅ Job fetching complete!")

        # Display results
        st.markdown("---")
        st.subheader("📊 Results Summary")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "Total Fetched",
                result.get("total_fetched", 0),
                help="Total jobs fetched from all sources"
            )

        with col2:
            st.metric(
                "Unique Jobs",
                result.get("unique_jobs", 0),
                help="Jobs after removing duplicates"
            )

        with col3:
            st.metric(
                "Duplicates Removed",
                result.get("duplicates", 0),
                help="Number of duplicate jobs filtered out"
            )

        with col4:
            st.metric(
                "Saved to DB",
                result.get("saved", 0),
                help="New jobs saved to database"
            )

        # Top match score
        if result.get("top_match_score"):
            st.success(f"🎯 Top match score: {result['top_match_score']:.1%}")

        # Success message
        if result.get("saved", 0) > 0:
            st.balloons()
            st.success(f"""
            ✅ Successfully fetched and saved {result.get('saved', 0)} new jobs!

            **Next steps:**
            1. Go to **📊 Job Matches** to review the jobs
            2. Select jobs for resume generation
            3. Track your applications
            """)

            # Button to view matches
            st.markdown("---")
            col1, col2, col3 = st.columns([2, 1, 2])
            with col2:
                if st.button("📊 View Job Matches", type="primary", use_container_width=True):
                    st.switch_page("pages/3_📊_Job_Matches.py")
        else:
            st.info("ℹ️ No new jobs found. All fetched jobs were already in the database.")

    else:
        progress_bar.progress(0)
        status_text.error("❌ Failed to fetch jobs. Please check your API keys and backend connection.")

# API Configuration Status
st.markdown("---")
st.subheader("🔑 API Configuration Status")

col1, col2 = st.columns(2)

with col1:
    st.markdown("**Required API Keys:**")
    st.markdown("""
    - RAPIDAPI_KEY (for JSearch)
    - ADZUNA_APP_ID (for Adzuna)
    - ADZUNA_API_KEY (for Adzuna)
    - ANTHROPIC_API_KEY (for Resume Customization)
    """)

with col2:
    st.markdown("**How to get API keys:**")
    st.markdown("""
    - [RapidAPI (JSearch)](https://rapidapi.com/letscrape-6bRBa3QguO5/api/jsearch)
    - [Adzuna API](https://developer.adzuna.com/signup)
    - [Anthropic API](https://console.anthropic.com/)
    """)

st.info("""
💡 **Tip:** Make sure you have configured your API keys in the `.env` file at the project root.
See `.env.example` for the required format.
""")

# Tips
st.markdown("---")
st.subheader("💡 Tips for Better Results")

col1, col2 = st.columns(2)

with col1:
    st.markdown("""
    **Optimize Your Search:**
    - Use specific job titles for better matches
    - Include multiple locations to get more results
    - Adjust "Posted Within" to balance recency vs. quantity
    - Use must-have keywords to filter irrelevant jobs
    """)

with col2:
    st.markdown("""
    **Rate Limits:**
    - Free tier APIs have rate limits
    - The system fetches up to 3 job titles per run
    - Space out your searches to avoid hitting limits
    - Consider upgrading to paid tiers for more quota
    """)
