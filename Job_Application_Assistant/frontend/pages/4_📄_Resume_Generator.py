import streamlit as st
import requests
import os
from pathlib import Path

st.set_page_config(page_title="Resume Generator", page_icon="📄", layout="wide")

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000/api")

st.title("📄 Resume Generator")
st.markdown("Generate customized resumes for top job matches using AI.")


# Fetch top jobs
def fetch_top_jobs(limit=30):
    """Fetch top matching jobs"""
    try:
        response = requests.get(f"{BACKEND_URL}/jobs", params={"limit": limit})
        if response.status_code == 200:
            return response.json()
        return []
    except Exception as e:
        st.error(f"Error fetching jobs: {e}")
        return []


# Fetch applications
def fetch_applications():
    """Fetch all applications with resume status"""
    try:
        response = requests.get(f"{BACKEND_URL}/applications")
        if response.status_code == 200:
            return response.json()
        return []
    except Exception as e:
        st.error(f"Error fetching applications: {e}")
        return []


# Generate resume batch
def generate_resumes_batch(job_ids):
    """Generate multiple resumes"""
    try:
        response = requests.post(f"{BACKEND_URL}/jobs/generate-resumes", json=job_ids, timeout=300)
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        st.error(f"Error generating resumes: {e}")
        return None


# Generate single resume
def generate_resume(job_id):
    """Generate resume for a single job"""
    try:
        response = requests.post(f"{BACKEND_URL}/jobs/{job_id}/generate-resume", timeout=60)
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        st.error(f"Error generating resume: {e}")
        return None


# Load preferences
def load_preferences():
    """Load current preferences"""
    try:
        response = requests.get(f"{BACKEND_URL}/preferences")
        if response.status_code == 200:
            return response.json()
        return None
    except:
        return None


# Check if master resume is uploaded
preferences = load_preferences()

if not preferences or not preferences.get("master_resume_path"):
    st.warning("⚠️ Please upload your master resume first!")
    st.info("Go to **⚙️ Preferences** page and upload your master resume (.docx file).")
    st.stop()

# Display settings
st.markdown("---")
st.subheader("⚙️ Resume Generation Settings")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Master Resume", "✅ Uploaded")
    st.caption(Path(preferences["master_resume_path"]).name)

with col2:
    st.metric("Customization Level", preferences.get("resume_customization_level", "Medium"))

with col3:
    st.metric("Target Count", preferences.get("num_resumes_to_generate", 15))

st.markdown("---")

# Tabs for different views
tab1, tab2 = st.tabs(["📋 Generate New Resumes", "📂 Generated Resumes"])

with tab1:
    st.subheader("Select Jobs for Resume Generation")

    # Fetch top jobs
    top_jobs = fetch_top_jobs(limit=50)

    if not top_jobs:
        st.info("ℹ️ No jobs found. Go to **🔍 Job Search** to fetch jobs first.")
    else:
        # Filter out jobs that already have resumes
        applications = fetch_applications()
        jobs_with_resumes = {app["job_id"] for app in applications if app.get("resume_path")}

        # Separate into categories
        jobs_without_resumes = [j for j in top_jobs if j["id"] not in jobs_with_resumes]
        jobs_with_resumes_list = [j for j in top_jobs if j["id"] in jobs_with_resumes]

        # Display statistics
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Jobs", len(top_jobs))
        with col2:
            st.metric("Without Resumes", len(jobs_without_resumes))
        with col3:
            st.metric("With Resumes", len(jobs_with_resumes_list))

        st.markdown("---")

        # Quick action: Generate for top N jobs
        st.subheader("🚀 Quick Generation")

        col1, col2 = st.columns([2, 1])

        with col1:
            num_to_generate = st.slider(
                "Number of top matches to generate resumes for",
                min_value=1,
                max_value=min(30, len(jobs_without_resumes)),
                value=min(preferences.get("num_resumes_to_generate", 15), len(jobs_without_resumes)),
                help="Generate resumes for the top N matching jobs"
            )

            # Show which jobs will be included
            with st.expander(f"Preview: Top {num_to_generate} jobs"):
                for i, job in enumerate(jobs_without_resumes[:num_to_generate], 1):
                    st.markdown(f"{i}. **{job['title']}** at {job['company']} (Match: {job.get('match_score', 0):.1%})")

        with col2:
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button(
                f"📄 Generate Top {num_to_generate} Resumes",
                type="primary",
                use_container_width=True,
                disabled=len(jobs_without_resumes) == 0
            ):
                # Get job IDs
                job_ids = [j["id"] for j in jobs_without_resumes[:num_to_generate]]

                # Show estimated cost
                # Rough estimate: 2 API calls per resume, ~1800 input + 1000 output tokens per call
                # Claude 3.5 Sonnet: $3/M input, $15/M output
                total_input = num_to_generate * 2 * 1800
                total_output = num_to_generate * 2 * 1000
                estimated_cost = (total_input / 1_000_000 * 3) + (total_output / 1_000_000 * 15)

                st.info(f"💰 Estimated cost: ${estimated_cost:.2f}")

                if st.button("✅ Confirm Generation"):
                    # Generate resumes
                    progress_bar = st.progress(0)
                    status_text = st.empty()

                    status_text.info(f"Generating {num_to_generate} resumes...")

                    result = generate_resumes_batch(job_ids)

                    if result:
                        progress_bar.progress(100)

                        st.success(f"""
                        ✅ Resume generation complete!
                        - Success: {result.get('success', 0)}
                        - Failed: {result.get('failed', 0)}
                        """)

                        if result.get('success', 0) > 0:
                            st.balloons()

                        # Show results
                        for res in result.get('results', []):
                            if res['status'] == 'success':
                                st.success(f"✅ Job {res['job_id']}: {res.get('resume_path', 'Generated')}")
                            else:
                                st.error(f"❌ Job {res['job_id']}: {res.get('message', 'Failed')}")

                        st.rerun()
                    else:
                        progress_bar.progress(0)
                        status_text.error("❌ Failed to generate resumes")

        st.markdown("---")

        # Manual selection
        st.subheader("🎯 Custom Selection")

        # Create a table for job selection
        selected_jobs = []

        for i, job in enumerate(jobs_without_resumes[:30], 1):
            col1, col2, col3, col4, col5 = st.columns([0.5, 3, 2, 1.5, 1])

            with col1:
                selected = st.checkbox("", key=f"select_{job['id']}", label_visibility="collapsed")
                if selected:
                    selected_jobs.append(job)

            with col2:
                st.markdown(f"**{job['title']}**")
                st.caption(job['company'])

            with col3:
                st.markdown(f"📍 {job.get('location', 'Unknown')}")

            with col4:
                match_score = job.get('match_score', 0)
                if match_score >= 0.8:
                    st.success(f"Match: {match_score:.1%}")
                elif match_score >= 0.6:
                    st.warning(f"Match: {match_score:.1%}")
                else:
                    st.error(f"Match: {match_score:.1%}")

            with col5:
                if st.button("📄 Generate", key=f"gen_{job['id']}"):
                    with st.spinner("Generating..."):
                        result = generate_resume(job['id'])
                        if result:
                            st.success("✅ Done!")
                            st.rerun()
                        else:
                            st.error("❌ Failed")

        # Batch generate selected
        if selected_jobs:
            st.markdown("---")
            col1, col2, col3 = st.columns([2, 1, 2])
            with col2:
                if st.button(
                    f"📄 Generate {len(selected_jobs)} Selected Resumes",
                    type="primary",
                    use_container_width=True
                ):
                    job_ids = [j["id"] for j in selected_jobs]

                    with st.spinner(f"Generating {len(selected_jobs)} resumes..."):
                        result = generate_resumes_batch(job_ids)

                        if result:
                            st.success(f"✅ Generated {result.get('success', 0)} resumes!")
                            st.rerun()

with tab2:
    st.subheader("📂 Generated Resumes")

    # Fetch applications with resumes
    applications = fetch_applications()
    apps_with_resumes = [app for app in applications if app.get("resume_path")]

    if not apps_with_resumes:
        st.info("ℹ️ No resumes generated yet. Go to the 'Generate New Resumes' tab to create some!")
    else:
        st.success(f"Found {len(apps_with_resumes)} generated resumes")

        # Display resumes in a table
        for app in apps_with_resumes:
            job = app.get("job", {})

            with st.expander(f"📄 {job.get('title', 'Unknown')} at {job.get('company', 'Unknown')}"):
                col1, col2, col3 = st.columns([2, 1, 1])

                with col1:
                    st.markdown(f"**Job:** {job.get('title', 'Unknown')}")
                    st.markdown(f"**Company:** {job.get('company', 'Unknown')}")
                    st.markdown(f"**Match Score:** {job.get('match_score', 0):.1%}")

                with col2:
                    st.markdown(f"**Status:** {app.get('status', 'pending')}")
                    st.markdown(f"**Generated:** {app.get('created_at', 'Unknown')[:10]}")

                with col3:
                    resume_path = app.get("resume_path", "")

                    # Download button
                    if resume_path and Path(resume_path).exists():
                        with open(resume_path, "rb") as f:
                            st.download_button(
                                label="⬇️ Download",
                                data=f,
                                file_name=Path(resume_path).name,
                                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                                use_container_width=True
                            )
                    else:
                        st.warning("File not found")

                    # Open job URL
                    if job.get("url"):
                        st.markdown(f"[🔗 View Job]({job['url']})")

                # Notes
                if app.get("notes"):
                    st.markdown("**Notes:**")
                    st.info(app["notes"])

st.markdown("---")

# Tips
st.subheader("💡 Tips")

col1, col2 = st.columns(2)

with col1:
    st.markdown("""
    **Resume Customization Levels:**
    - **Light:** Minimal changes, quick generation
    - **Medium:** Balanced customization (recommended)
    - **Heavy:** Extensive customization, takes longer
    """)

with col2:
    st.markdown("""
    **Best Practices:**
    - Review generated resumes before submitting
    - Customize further if needed for specific applications
    - Keep track of which resume version you sent where
    - Update your master resume regularly
    """)

# Cost estimation
st.markdown("---")
st.subheader("💰 Cost Estimation")

num_for_estimate = st.number_input(
    "Estimate cost for generating this many resumes:",
    min_value=1,
    max_value=50,
    value=15,
    step=1
)

# Rough estimate based on current pricing
total_input = num_for_estimate * 2 * 1800  # 2 API calls per resume
total_output = num_for_estimate * 2 * 1000
input_cost = (total_input / 1_000_000) * 3  # $3 per million input tokens
output_cost = (total_output / 1_000_000) * 15  # $15 per million output tokens
total_cost = input_cost + output_cost

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Input Tokens", f"{total_input:,}")

with col2:
    st.metric("Output Tokens", f"{total_output:,}")

with col3:
    st.metric("Estimated Cost", f"${total_cost:.2f}")

st.info("💡 Costs are estimates based on Claude 3.5 Sonnet pricing. Actual costs may vary.")
