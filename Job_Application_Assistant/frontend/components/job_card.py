import streamlit as st
from datetime import datetime
from typing import Dict, Any


def render_job_card(job: Dict[str, Any], show_actions: bool = True):
    """
    Render a job card with all details

    Args:
        job: Job dictionary from API
        show_actions: Whether to show action buttons
    """
    # Determine match score color
    match_score = job.get("match_score", 0) or 0
    if match_score >= 0.8:
        score_color = "🟢"
        score_class = "green"
    elif match_score >= 0.6:
        score_color = "🟡"
        score_class = "orange"
    else:
        score_color = "🔴"
        score_class = "red"

    # Create expander for job
    with st.expander(
        f"{score_color} **{job['title']}** at **{job['company']}** - Match: {match_score:.2%}",
        expanded=False
    ):
        # Header row
        col1, col2, col3 = st.columns([2, 1, 1])

        with col1:
            st.markdown(f"### {job['title']}")
            st.markdown(f"**{job['company']}**")

        with col2:
            st.metric("Match Score", f"{match_score:.1%}")

        with col3:
            # Badges
            if job.get("is_remote"):
                st.markdown("🏠 **Remote**")
            st.markdown(f"📍 {job.get('location', 'Unknown')}")

        st.markdown("---")

        # Details row
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.markdown("**Source**")
            source = job.get("source", "Unknown")
            if source == "JSearch":
                st.markdown("🔍 JSearch")
            elif source == "Adzuna":
                st.markdown("🅰️ Adzuna")
            else:
                st.markdown(f"📌 {source}")

        with col2:
            st.markdown("**Job Type**")
            st.markdown(job.get("job_type", "Unknown"))

        with col3:
            st.markdown("**Experience**")
            st.markdown(job.get("experience_level", "Unknown"))

        with col4:
            st.markdown("**Posted**")
            posted_date = job.get("posted_date")
            if posted_date:
                if isinstance(posted_date, str):
                    try:
                        posted_date = datetime.fromisoformat(posted_date.replace("Z", "+00:00"))
                    except:
                        pass
                if isinstance(posted_date, datetime):
                    days_ago = (datetime.now() - posted_date.replace(tzinfo=None)).days
                    st.markdown(f"{days_ago}d ago")
                else:
                    st.markdown("Unknown")
            else:
                st.markdown("Unknown")

        # Salary
        if job.get("salary_min") or job.get("salary_max"):
            st.markdown("**Salary Range**")
            if job.get("salary_min") and job.get("salary_max"):
                st.markdown(f"💰 ${job['salary_min']:,} - ${job['salary_max']:,}")
            elif job.get("salary_min"):
                st.markdown(f"💰 ${job['salary_min']:,}+")
            elif job.get("salary_max"):
                st.markdown(f"💰 Up to ${job['salary_max']:,}")

        # Match explanation
        if job.get("match_explanation"):
            st.markdown("**Why This Matches**")
            st.info(job["match_explanation"])

        # Description
        st.markdown("**Job Description**")
        description = job.get("description", "No description available")
        # Truncate long descriptions
        if len(description) > 1000:
            with st.expander("View full description"):
                st.markdown(description)
            st.markdown(description[:1000] + "...")
        else:
            st.markdown(description)

        # Actions
        if show_actions:
            st.markdown("---")
            col1, col2, col3, col4 = st.columns(4)

            with col1:
                if st.button("🔗 Open Job URL", key=f"open_{job['id']}"):
                    st.markdown(f"[Open in new tab]({job['url']})")
                    # JavaScript to open in new tab
                    st.markdown(
                        f'<a href="{job["url"]}" target="_blank">Click here to open</a>',
                        unsafe_allow_html=True
                    )

            with col2:
                if st.button("📄 Generate Resume", key=f"resume_{job['id']}"):
                    st.session_state[f"generate_resume_{job['id']}"] = True

            with col3:
                if st.button("✅ Mark as Applied", key=f"applied_{job['id']}"):
                    st.session_state[f"mark_applied_{job['id']}"] = True

            with col4:
                if st.button("❌ Not Interested", key=f"not_interested_{job['id']}"):
                    st.session_state[f"not_interested_{job['id']}"] = True


def render_job_summary_card(job: Dict[str, Any]):
    """
    Render a compact job summary card

    Args:
        job: Job dictionary from API
    """
    match_score = job.get("match_score", 0) or 0
    if match_score >= 0.8:
        score_color = "green"
    elif match_score >= 0.6:
        score_color = "orange"
    else:
        score_color = "red"

    st.markdown(f"""
    <div style="border: 1px solid #ddd; border-radius: 5px; padding: 10px; margin: 5px 0;">
        <h4>{job['title']}</h4>
        <p><strong>{job['company']}</strong> - {job.get('location', 'Unknown')}</p>
        <p>Match Score: <span style="color: {score_color};">{match_score:.1%}</span></p>
    </div>
    """, unsafe_allow_html=True)
