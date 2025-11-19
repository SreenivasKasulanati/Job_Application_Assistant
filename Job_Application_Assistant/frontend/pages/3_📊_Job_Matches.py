import streamlit as st
import requests
import os
import sys
from pathlib import Path

# Add parent directory to path to import components
sys.path.append(str(Path(__file__).parent.parent))
from components.job_card import render_job_card

st.set_page_config(page_title="Job Matches", page_icon="📊", layout="wide")

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000/api")

st.title("📊 Job Matches")
st.markdown("Review and filter jobs ranked by match score.")


# Fetch jobs from backend
def fetch_jobs(min_score=None, source=None, is_remote=None, company=None):
    """Fetch jobs with filters"""
    try:
        params = {"limit": 100}
        if min_score is not None:
            params["min_score"] = min_score
        if source:
            params["source"] = source
        if is_remote is not None:
            params["is_remote"] = is_remote
        if company:
            params["company"] = company

        response = requests.get(f"{BACKEND_URL}/jobs", params=params)
        if response.status_code == 200:
            return response.json()
        return []
    except Exception as e:
        st.error(f"Error fetching jobs: {e}")
        return []


# Generate resume for job
def generate_resume(job_id):
    """Generate customized resume for a job"""
    try:
        response = requests.post(f"{BACKEND_URL}/jobs/{job_id}/generate-resume")
        return response.status_code == 200, response.json() if response.status_code == 200 else None
    except Exception as e:
        st.error(f"Error generating resume: {e}")
        return False, None


# Create application
def create_application(job_id, status="applied"):
    """Create or update application record"""
    try:
        response = requests.post(
            f"{BACKEND_URL}/applications",
            json={"job_id": job_id, "status": status}
        )
        return response.status_code == 200
    except Exception as e:
        st.error(f"Error creating application: {e}")
        return False


# Sidebar filters
st.sidebar.header("🔍 Filters")

# Match score filter
min_score = st.sidebar.slider(
    "Minimum Match Score",
    min_value=0.0,
    max_value=1.0,
    value=0.0,
    step=0.05,
    help="Filter jobs by minimum match score"
)

# Source filter
source_filter = st.sidebar.selectbox(
    "Source",
    options=["All", "JSearch", "Adzuna"],
    help="Filter by job source"
)
source = None if source_filter == "All" else source_filter

# Remote filter
remote_filter = st.sidebar.selectbox(
    "Remote Status",
    options=["All", "Remote Only", "On-site Only"],
    help="Filter by remote status"
)
is_remote = None if remote_filter == "All" else (True if remote_filter == "Remote Only" else False)

# Company search
company_search = st.sidebar.text_input(
    "Search Company",
    placeholder="Enter company name...",
    help="Filter by company name"
)

# Sort options
sort_by = st.sidebar.selectbox(
    "Sort By",
    options=["Match Score (High to Low)", "Match Score (Low to High)", "Recently Posted"],
    help="Sort jobs"
)

# Fetch jobs
jobs = fetch_jobs(
    min_score=min_score if min_score > 0 else None,
    source=source,
    is_remote=is_remote,
    company=company_search if company_search else None
)

# Apply client-side sorting
if sort_by == "Match Score (Low to High)":
    jobs.sort(key=lambda x: x.get("match_score", 0))
elif sort_by == "Recently Posted":
    jobs.sort(key=lambda x: x.get("posted_date", ""), reverse=True)
# Default is already sorted by match score (high to low)

# Display statistics
st.markdown("---")
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Jobs", len(jobs))

with col2:
    if jobs:
        avg_score = sum(j.get("match_score", 0) for j in jobs) / len(jobs)
        st.metric("Average Match", f"{avg_score:.1%}")
    else:
        st.metric("Average Match", "N/A")

with col3:
    remote_count = sum(1 for j in jobs if j.get("is_remote"))
    st.metric("Remote Jobs", remote_count)

with col4:
    if jobs:
        top_score = max(j.get("match_score", 0) for j in jobs)
        st.metric("Top Match", f"{top_score:.1%}")
    else:
        st.metric("Top Match", "N/A")

st.markdown("---")

# Check if there are jobs
if not jobs:
    st.info("""
    ℹ️ No jobs found matching your filters.

    **Suggestions:**
    - Lower the minimum match score filter
    - Go to **🔍 Job Search** to fetch more jobs
    - Adjust your filters in the sidebar
    """)
    st.stop()

# Display jobs
st.subheader(f"Found {len(jobs)} matching jobs")

# Pagination
jobs_per_page = 10
total_pages = (len(jobs) - 1) // jobs_per_page + 1

if "current_page" not in st.session_state:
    st.session_state.current_page = 1

# Page navigation
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    page_cols = st.columns([1, 3, 1])
    with page_cols[0]:
        if st.button("⬅️ Previous", disabled=st.session_state.current_page == 1):
            st.session_state.current_page -= 1
            st.rerun()
    with page_cols[1]:
        st.markdown(f"<center>Page {st.session_state.current_page} of {total_pages}</center>", unsafe_allow_html=True)
    with page_cols[2]:
        if st.button("Next ➡️", disabled=st.session_state.current_page == total_pages):
            st.session_state.current_page += 1
            st.rerun()

# Get jobs for current page
start_idx = (st.session_state.current_page - 1) * jobs_per_page
end_idx = start_idx + jobs_per_page
page_jobs = jobs[start_idx:end_idx]

# Batch actions
st.markdown("---")
st.subheader("📄 Batch Actions")

col1, col2 = st.columns([3, 1])

with col1:
    # Select jobs for bulk actions
    selected_jobs = st.multiselect(
        "Select jobs for batch resume generation",
        options=[f"{j['id']}: {j['title']} at {j['company']}" for j in page_jobs],
        help="Select multiple jobs to generate resumes in batch"
    )

with col2:
    if st.button("📄 Generate Selected Resumes", type="primary", disabled=not selected_jobs):
        selected_ids = [int(s.split(":")[0]) for s in selected_jobs]

        progress_bar = st.progress(0)
        status_text = st.empty()

        for i, job_id in enumerate(selected_ids):
            status_text.info(f"Generating resume {i+1}/{len(selected_ids)}...")
            success, result = generate_resume(job_id)

            progress_bar.progress((i + 1) / len(selected_ids))

            if success:
                st.success(f"✅ Generated resume for job {job_id}")
            else:
                st.error(f"❌ Failed to generate resume for job {job_id}")

        status_text.success("✅ Batch resume generation complete!")
        st.balloons()

st.markdown("---")

# Display job cards
for job in page_jobs:
    render_job_card(job, show_actions=True)

    # Handle actions from session state
    if st.session_state.get(f"generate_resume_{job['id']}", False):
        with st.spinner(f"Generating resume for {job['title']}..."):
            success, result = generate_resume(job["id"])
            if success:
                st.success(f"✅ Resume generated: {result.get('resume_path', 'Unknown')}")
                st.info("Go to **📄 Resume Generator** page to download it.")
            else:
                st.error("❌ Failed to generate resume")
        st.session_state[f"generate_resume_{job['id']}"] = False

    if st.session_state.get(f"mark_applied_{job['id']}", False):
        success = create_application(job["id"], status="applied")
        if success:
            st.success(f"✅ Marked as applied: {job['title']}")
            st.info("Go to **📈 Application Tracker** to manage your applications.")
        else:
            st.error("❌ Failed to create application record")
        st.session_state[f"mark_applied_{job['id']}"] = False

    if st.session_state.get(f"not_interested_{job['id']}", False):
        st.info(f"Job marked as not interested: {job['title']}")
        # Could implement hiding or filtering these jobs
        st.session_state[f"not_interested_{job['id']}"] = False

    st.markdown("---")

# Page navigation (bottom)
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    page_cols = st.columns([1, 3, 1])
    with page_cols[0]:
        if st.button("⬅️ Prev", disabled=st.session_state.current_page == 1, key="prev_bottom"):
            st.session_state.current_page -= 1
            st.rerun()
    with page_cols[1]:
        st.markdown(f"<center>Page {st.session_state.current_page} of {total_pages}</center>", unsafe_allow_html=True)
    with page_cols[2]:
        if st.button("Next ➡️", disabled=st.session_state.current_page == total_pages, key="next_bottom"):
            st.session_state.current_page += 1
            st.rerun()

# Export option
st.markdown("---")
st.subheader("💾 Export Options")

col1, col2 = st.columns(2)

with col1:
    if st.button("📥 Export to CSV"):
        import pandas as pd

        # Convert jobs to DataFrame
        df = pd.DataFrame(jobs)
        csv = df.to_csv(index=False)

        st.download_button(
            label="Download CSV",
            data=csv,
            file_name="job_matches.csv",
            mime="text/csv"
        )

with col2:
    st.info("Export functionality allows you to save job data for external analysis.")
