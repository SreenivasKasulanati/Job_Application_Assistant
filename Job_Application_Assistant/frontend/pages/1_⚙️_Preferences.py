import streamlit as st
import requests
import os
from pathlib import Path

st.set_page_config(page_title="Preferences", page_icon="⚙️", layout="wide")

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000/api")

st.title("⚙️ Preferences")
st.markdown("Configure your job search preferences to get the best matches.")

# Load existing preferences
def load_preferences():
    """Load existing preferences from backend"""
    try:
        response = requests.get(f"{BACKEND_URL}/preferences")
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        st.error(f"Error loading preferences: {e}")
        return None


# Save preferences
def save_preferences(data):
    """Save preferences to backend"""
    try:
        response = requests.post(f"{BACKEND_URL}/preferences", json=data)
        return response.status_code == 200
    except Exception as e:
        st.error(f"Error saving preferences: {e}")
        return False


# Load existing preferences
existing_prefs = load_preferences()

# Create form
with st.form("preferences_form"):
    st.subheader("📍 Role & Location")

    col1, col2 = st.columns(2)

    with col1:
        job_titles_input = st.text_area(
            "Job Titles (one per line)",
            value="\n".join(existing_prefs.get("job_titles", [])) if existing_prefs else "Data Scientist\nMachine Learning Engineer",
            help="Enter job titles you're interested in, one per line"
        )

        remote_preference = st.radio(
            "Remote Preference",
            options=["No", "Yes", "Hybrid"],
            index=["No", "Yes", "Hybrid"].index(existing_prefs.get("remote_preference", "No")) if existing_prefs else 0,
            horizontal=True
        )

    with col2:
        locations_input = st.text_area(
            "Locations (one per line)",
            value="\n".join(existing_prefs.get("locations", [])) if existing_prefs else "San Francisco, CA\nNew York, NY\nRemote",
            help="Enter preferred locations, one per line. Include 'Remote' if applicable"
        )

    col1, col2 = st.columns(2)

    with col1:
        requires_sponsorship = st.checkbox(
            "Requires visa sponsorship",
            value=existing_prefs.get("requires_sponsorship", False) if existing_prefs else False
        )

    with col2:
        h1b_transfer_ok = st.checkbox(
            "H1B transfer acceptable",
            value=existing_prefs.get("h1b_transfer_ok", False) if existing_prefs else False,
            disabled=not requires_sponsorship
        )

    st.markdown("---")
    st.subheader("💼 Job Details")

    col1, col2 = st.columns(2)

    with col1:
        experience_levels = st.multiselect(
            "Experience Level",
            options=["Entry", "Mid", "Senior", "Lead"],
            default=existing_prefs.get("experience_level", ["Mid", "Senior"]) if existing_prefs else ["Mid", "Senior"]
        )

        job_types = st.multiselect(
            "Job Type",
            options=["Full-time", "Contract", "Part-time", "Internship"],
            default=existing_prefs.get("job_type", ["Full-time"]) if existing_prefs else ["Full-time"]
        )

    with col2:
        col2_1, col2_2 = st.columns(2)
        with col2_1:
            salary_min = st.number_input(
                "Minimum Salary ($)",
                min_value=0,
                max_value=500000,
                value=existing_prefs.get("salary_min", 0) if existing_prefs and existing_prefs.get("salary_min") else 0,
                step=5000,
                help="Leave as 0 for no minimum"
            )
        with col2_2:
            salary_max = st.number_input(
                "Maximum Salary ($)",
                min_value=0,
                max_value=1000000,
                value=existing_prefs.get("salary_max", 0) if existing_prefs and existing_prefs.get("salary_max") else 0,
                step=5000,
                help="Leave as 0 for no maximum"
            )

        posted_within_days = st.selectbox(
            "Posted Within",
            options=[1, 7, 14, 30],
            index=[1, 7, 14, 30].index(existing_prefs.get("posted_within_days", 7)) if existing_prefs else 1,
            format_func=lambda x: f"{x} day{'s' if x > 1 else ''}"
        )

    st.markdown("---")
    st.subheader("🔑 Keywords")

    col1, col2, col3 = st.columns(3)

    with col1:
        must_have_keywords_input = st.text_area(
            "Must-Have Skills (one per line)",
            value="\n".join(existing_prefs.get("must_have_keywords", [])) if existing_prefs else "Python\nMachine Learning\nSQL",
            help="These keywords are required",
            height=150
        )

    with col2:
        nice_to_have_keywords_input = st.text_area(
            "Nice-to-Have Skills (one per line)",
            value="\n".join(existing_prefs.get("nice_to_have_keywords", [])) if existing_prefs else "TensorFlow\nPyTorch\nAWS",
            help="Bonus points for these",
            height=150
        )

    with col3:
        exclude_keywords_input = st.text_area(
            "Exclude Keywords (one per line)",
            value="\n".join(existing_prefs.get("exclude_keywords", [])) if existing_prefs else "",
            help="Avoid jobs with these terms",
            height=150
        )

    st.markdown("---")
    st.subheader("🏢 Company Preferences")

    col1, col2 = st.columns(2)

    with col1:
        company_size_prefs = st.multiselect(
            "Company Size",
            options=["Startup (1-50)", "Mid-size (51-1000)", "Enterprise (1000+)"],
            default=existing_prefs.get("company_size_prefs", []) if existing_prefs else []
        )

        industries_input = st.text_area(
            "Industries (one per line)",
            value="\n".join(existing_prefs.get("industries", [])) if existing_prefs else "Technology\nFinance\nHealthcare",
            help="Preferred industries"
        )

    with col2:
        target_companies_input = st.text_area(
            "Target Companies (one per line, optional)",
            value="\n".join(existing_prefs.get("target_companies", [])) if existing_prefs else "",
            help="Specific companies you want to target"
        )

        exclude_companies_input = st.text_area(
            "Exclude Companies (one per line, optional)",
            value="\n".join(existing_prefs.get("exclude_companies", [])) if existing_prefs else "",
            help="Companies to avoid"
        )

    st.markdown("---")
    st.subheader("⚙️ Search Settings")

    col1, col2, col3 = st.columns(3)

    with col1:
        jobs_per_day = st.slider(
            "Jobs per day",
            min_value=10,
            max_value=100,
            value=existing_prefs.get("jobs_per_day", 50) if existing_prefs else 50,
            step=5,
            help="Maximum number of jobs to fetch per day"
        )

    with col2:
        num_resumes_to_generate = st.slider(
            "Number of resumes to generate",
            min_value=5,
            max_value=30,
            value=existing_prefs.get("num_resumes_to_generate", 15) if existing_prefs else 15,
            step=1,
            help="Top N jobs to generate customized resumes for"
        )

    with col3:
        resume_customization_level = st.radio(
            "Resume customization level",
            options=["Light", "Medium", "Heavy"],
            index=["Light", "Medium", "Heavy"].index(existing_prefs.get("resume_customization_level", "Medium")) if existing_prefs else 1,
            help="How much to customize resumes"
        )

    st.markdown("---")
    st.subheader("📄 Master Resume")

    # File uploader
    uploaded_file = st.file_uploader(
        "Upload Master Resume (.docx)",
        type=["docx"],
        help="Upload your master resume in Word format"
    )

    # Show current resume if exists
    if existing_prefs and existing_prefs.get("master_resume_path"):
        st.info(f"Current resume: {existing_prefs['master_resume_path']}")

    # Handle file upload
    master_resume_path = existing_prefs.get("master_resume_path") if existing_prefs else None
    if uploaded_file is not None:
        # Save uploaded file
        upload_dir = Path("data")
        upload_dir.mkdir(exist_ok=True)
        resume_path = upload_dir / "master_resume.docx"

        with open(resume_path, "wb") as f:
            f.write(uploaded_file.getbuffer())

        master_resume_path = str(resume_path)
        st.success(f"Resume uploaded: {resume_path}")

    st.markdown("---")

    # Form buttons
    col1, col2, col3 = st.columns([2, 1, 1])

    with col2:
        submitted = st.form_submit_button("💾 Save Preferences", use_container_width=True, type="primary")

    with col3:
        reset = st.form_submit_button("🔄 Reset to Defaults", use_container_width=True)

    if submitted:
        # Parse inputs
        job_titles = [t.strip() for t in job_titles_input.split("\n") if t.strip()]
        locations = [l.strip() for l in locations_input.split("\n") if l.strip()]
        must_have_keywords = [k.strip() for k in must_have_keywords_input.split("\n") if k.strip()]
        nice_to_have_keywords = [k.strip() for k in nice_to_have_keywords_input.split("\n") if k.strip()]
        exclude_keywords = [k.strip() for k in exclude_keywords_input.split("\n") if k.strip()]
        industries = [i.strip() for i in industries_input.split("\n") if i.strip()]
        target_companies = [c.strip() for c in target_companies_input.split("\n") if c.strip()]
        exclude_companies = [c.strip() for c in exclude_companies_input.split("\n") if c.strip()]

        # Validation
        if not job_titles:
            st.error("Please enter at least one job title")
        elif not locations:
            st.error("Please enter at least one location")
        else:
            # Prepare data
            preferences_data = {
                "job_titles": job_titles,
                "locations": locations,
                "remote_preference": remote_preference,
                "requires_sponsorship": requires_sponsorship,
                "h1b_transfer_ok": h1b_transfer_ok if requires_sponsorship else False,
                "experience_level": experience_levels,
                "job_type": job_types,
                "salary_min": salary_min if salary_min > 0 else None,
                "salary_max": salary_max if salary_max > 0 else None,
                "posted_within_days": posted_within_days,
                "must_have_keywords": must_have_keywords,
                "nice_to_have_keywords": nice_to_have_keywords,
                "exclude_keywords": exclude_keywords,
                "company_size_prefs": company_size_prefs,
                "industries": industries,
                "target_companies": target_companies if target_companies else [],
                "exclude_companies": exclude_companies if exclude_companies else [],
                "jobs_per_day": jobs_per_day,
                "num_resumes_to_generate": num_resumes_to_generate,
                "master_resume_path": master_resume_path,
                "resume_customization_level": resume_customization_level
            }

            # Save preferences
            if save_preferences(preferences_data):
                st.success("✅ Preferences saved successfully!")
                st.balloons()
                st.rerun()
            else:
                st.error("❌ Failed to save preferences. Please check the backend connection.")

    if reset:
        st.warning("Reset functionality will clear all preferences. Refresh the page to see default values.")
        # Could implement actual reset by sending empty preferences


# Display current preferences summary
if existing_prefs:
    st.markdown("---")
    st.subheader("📋 Current Preferences Summary")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Job Titles", len(existing_prefs.get("job_titles", [])))
        st.metric("Must-Have Skills", len(existing_prefs.get("must_have_keywords", [])))

    with col2:
        st.metric("Locations", len(existing_prefs.get("locations", [])))
        st.metric("Jobs per Day", existing_prefs.get("jobs_per_day", 0))

    with col3:
        st.metric("Experience Levels", len(existing_prefs.get("experience_level", [])))
        st.metric("Resumes to Generate", existing_prefs.get("num_resumes_to_generate", 0))
