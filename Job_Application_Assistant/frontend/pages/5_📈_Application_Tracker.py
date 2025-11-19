import streamlit as st
import requests
import os
from datetime import datetime
import pandas as pd

st.set_page_config(page_title="Application Tracker", page_icon="📈", layout="wide")

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000/api")

st.title("📈 Application Tracker")
st.markdown("Track and manage your job applications.")


# Fetch applications
def fetch_applications(status=None):
    """Fetch applications with optional status filter"""
    try:
        params = {}
        if status:
            params["status"] = status

        response = requests.get(f"{BACKEND_URL}/applications", params=params)
        if response.status_code == 200:
            return response.json()
        return []
    except Exception as e:
        st.error(f"Error fetching applications: {e}")
        return []


# Update application
def update_application(app_id, data):
    """Update an application"""
    try:
        response = requests.put(f"{BACKEND_URL}/applications/{app_id}", json=data)
        return response.status_code == 200
    except Exception as e:
        st.error(f"Error updating application: {e}")
        return False


# Create application
def create_application(job_id, status="pending"):
    """Create a new application"""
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

status_filter = st.sidebar.selectbox(
    "Filter by Status",
    options=["All", "pending", "applied", "interview", "offer", "rejected", "declined"],
    format_func=lambda x: x.title() if x != "All" else "All"
)

# Fetch applications
applications = fetch_applications(status=None if status_filter == "All" else status_filter)

# Statistics
st.markdown("---")
st.subheader("📊 Application Statistics")

# Calculate statistics
total_apps = len(applications)
status_counts = {}
for app in applications:
    status = app.get("status", "pending")
    status_counts[status] = status_counts.get(status, 0) + 1

col1, col2, col3, col4, col5, col6 = st.columns(6)

with col1:
    st.metric("Total", total_apps)

with col2:
    st.metric("Pending", status_counts.get("pending", 0))

with col3:
    st.metric("Applied", status_counts.get("applied", 0))

with col4:
    st.metric("Interviews", status_counts.get("interview", 0))

with col5:
    st.metric("Offers", status_counts.get("offer", 0))

with col6:
    st.metric("Rejected", status_counts.get("rejected", 0))

st.markdown("---")

# Check if there are applications
if not applications:
    st.info("""
    ℹ️ No applications found.

    **Get Started:**
    1. Go to **📊 Job Matches** to review jobs
    2. Generate resumes for top matches
    3. Mark jobs as applied to track them here
    """)
    st.stop()

# Display applications
st.subheader(f"Showing {len(applications)} applications")

# Sort options
sort_by = st.selectbox(
    "Sort by",
    options=["Created Date (Newest)", "Created Date (Oldest)", "Company A-Z", "Status"],
    key="sort_applications"
)

# Apply sorting
if sort_by == "Created Date (Newest)":
    applications.sort(key=lambda x: x.get("created_at", ""), reverse=True)
elif sort_by == "Created Date (Oldest)":
    applications.sort(key=lambda x: x.get("created_at", ""))
elif sort_by == "Company A-Z":
    applications.sort(key=lambda x: x.get("job", {}).get("company", ""))
elif sort_by == "Status":
    applications.sort(key=lambda x: x.get("status", ""))

st.markdown("---")

# Display applications in expandable cards
for app in applications:
    job = app.get("job", {})
    status = app.get("status", "pending")

    # Status emoji
    status_emoji = {
        "pending": "⏳",
        "applied": "✉️",
        "interview": "🎯",
        "offer": "🎉",
        "rejected": "❌",
        "declined": "🚫"
    }
    emoji = status_emoji.get(status, "📋")

    # Status color
    if status == "offer":
        status_color = "green"
    elif status == "interview":
        status_color = "blue"
    elif status == "applied":
        status_color = "orange"
    elif status in ["rejected", "declined"]:
        status_color = "red"
    else:
        status_color = "gray"

    with st.expander(
        f"{emoji} **{job.get('title', 'Unknown')}** at **{job.get('company', 'Unknown')}** - {status.title()}",
        expanded=False
    ):
        col1, col2, col3 = st.columns([2, 1, 1])

        with col1:
            st.markdown(f"### {job.get('title', 'Unknown')}")
            st.markdown(f"**{job.get('company', 'Unknown')}**")
            st.markdown(f"📍 {job.get('location', 'Unknown')}")

            if job.get("url"):
                st.markdown(f"[🔗 View Job Posting]({job['url']})")

        with col2:
            st.markdown("**Match Score**")
            match_score = job.get("match_score", 0)
            if match_score:
                st.success(f"{match_score:.1%}")
            else:
                st.info("N/A")

            st.markdown("**Source**")
            st.info(job.get("source", "Unknown"))

        with col3:
            st.markdown("**Created**")
            created_at = app.get("created_at", "")
            if created_at:
                try:
                    created_date = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
                    st.info(created_date.strftime("%Y-%m-%d"))
                except:
                    st.info(created_at[:10])
            else:
                st.info("Unknown")

            if app.get("applied_at"):
                st.markdown("**Applied**")
                applied_at = app.get("applied_at", "")
                try:
                    applied_date = datetime.fromisoformat(applied_at.replace("Z", "+00:00"))
                    st.info(applied_date.strftime("%Y-%m-%d"))
                except:
                    st.info(applied_at[:10])

        st.markdown("---")

        # Update form
        with st.form(f"update_form_{app['id']}"):
            st.markdown("**Update Application**")

            update_col1, update_col2 = st.columns(2)

            with update_col1:
                new_status = st.selectbox(
                    "Status",
                    options=["pending", "applied", "interview", "offer", "rejected", "declined"],
                    index=["pending", "applied", "interview", "offer", "rejected", "declined"].index(status),
                    key=f"status_{app['id']}",
                    format_func=lambda x: x.title()
                )

                applied_date = st.date_input(
                    "Applied Date",
                    value=datetime.fromisoformat(app["applied_at"].replace("Z", "+00:00")).date()
                    if app.get("applied_at") else None,
                    key=f"applied_{app['id']}"
                )

                interview_date = st.date_input(
                    "Interview Date (optional)",
                    value=datetime.fromisoformat(app["interview_date"].replace("Z", "+00:00")).date()
                    if app.get("interview_date") else None,
                    key=f"interview_{app['id']}"
                )

            with update_col2:
                notes = st.text_area(
                    "Notes",
                    value=app.get("notes", ""),
                    key=f"notes_{app['id']}",
                    height=150,
                    help="Add any notes about this application"
                )

            # Resume info
            if app.get("resume_path"):
                st.info(f"📄 Resume: {app['resume_path']}")

            # Submit button
            submitted = st.form_submit_button("💾 Update Application", type="primary")

            if submitted:
                update_data = {
                    "status": new_status,
                    "notes": notes if notes else None,
                    "applied_at": applied_date.isoformat() if applied_date else None,
                    "interview_date": interview_date.isoformat() if interview_date else None
                }

                if update_application(app["id"], update_data):
                    st.success("✅ Application updated successfully!")
                    st.rerun()
                else:
                    st.error("❌ Failed to update application")

        # Quick actions
        st.markdown("---")
        quick_col1, quick_col2, quick_col3 = st.columns(3)

        with quick_col1:
            if st.button(f"✉️ Mark as Applied", key=f"quick_applied_{app['id']}"):
                if update_application(app["id"], {"status": "applied", "applied_at": datetime.now().isoformat()}):
                    st.success("✅ Marked as applied!")
                    st.rerun()

        with quick_col2:
            if st.button(f"🎯 Schedule Interview", key=f"quick_interview_{app['id']}"):
                if update_application(app["id"], {"status": "interview"}):
                    st.success("✅ Status updated to interview!")
                    st.rerun()

        with quick_col3:
            if st.button(f"❌ Mark as Rejected", key=f"quick_rejected_{app['id']}"):
                if update_application(app["id"], {"status": "rejected"}):
                    st.info("Marked as rejected")
                    st.rerun()

    st.markdown("---")

# Bulk actions
st.markdown("---")
st.subheader("📦 Bulk Actions")

col1, col2 = st.columns(2)

with col1:
    if st.button("📥 Export All Applications to CSV"):
        # Convert to DataFrame
        export_data = []
        for app in applications:
            job = app.get("job", {})
            export_data.append({
                "Job Title": job.get("title", ""),
                "Company": job.get("company", ""),
                "Location": job.get("location", ""),
                "Status": app.get("status", ""),
                "Match Score": job.get("match_score", 0),
                "Applied Date": app.get("applied_at", ""),
                "Interview Date": app.get("interview_date", ""),
                "Notes": app.get("notes", ""),
                "Job URL": job.get("url", ""),
                "Resume Path": app.get("resume_path", "")
            })

        df = pd.DataFrame(export_data)
        csv = df.to_csv(index=False)

        st.download_button(
            label="⬇️ Download CSV",
            data=csv,
            file_name=f"applications_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )

with col2:
    st.info("More bulk actions coming soon!")

# Application funnel
st.markdown("---")
st.subheader("📊 Application Funnel")

if applications:
    funnel_data = {
        "Stage": ["Pending", "Applied", "Interview", "Offer"],
        "Count": [
            status_counts.get("pending", 0),
            status_counts.get("applied", 0),
            status_counts.get("interview", 0),
            status_counts.get("offer", 0)
        ]
    }

    import plotly.graph_objects as go

    fig = go.Figure(go.Funnel(
        y=funnel_data["Stage"],
        x=funnel_data["Count"],
        textinfo="value+percent initial"
    ))

    fig.update_layout(
        height=400,
        margin=dict(l=50, r=50, t=50, b=50)
    )

    st.plotly_chart(fig, use_container_width=True)

# Tips
st.markdown("---")
st.subheader("💡 Tips for Application Tracking")

col1, col2 = st.columns(2)

with col1:
    st.markdown("""
    **Stay Organized:**
    - Update status immediately after each step
    - Add detailed notes about interviews and interactions
    - Track interview dates and follow-ups
    - Keep copies of all submitted materials
    """)

with col2:
    st.markdown("""
    **Best Practices:**
    - Follow up 1 week after applying
    - Send thank-you notes after interviews
    - Keep your resume versions organized
    - Note any specific requirements or deadlines
    """)
