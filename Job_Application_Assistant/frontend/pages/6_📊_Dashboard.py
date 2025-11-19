import streamlit as st
import requests
import os
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import pandas as pd

st.set_page_config(page_title="Dashboard", page_icon="📊", layout="wide")

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000/api")

st.title("📊 Analytics Dashboard")
st.markdown("Visualize your job search progress and insights.")


# Fetch statistics
def fetch_stats():
    """Fetch dashboard statistics from backend"""
    try:
        response = requests.get(f"{BACKEND_URL}/stats")
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        st.error(f"Error fetching statistics: {e}")
        return None


# Fetch stats
stats = fetch_stats()

if not stats:
    st.warning("⚠️ Unable to load statistics. Please check the backend connection.")
    st.stop()

# Key Metrics Row
st.markdown("---")
st.subheader("📈 Key Metrics")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Total Jobs (30 days)",
        stats.get("total_jobs_30_days", 0),
        help="Total jobs fetched in the last 30 days"
    )

with col2:
    st.metric(
        "Total Applications",
        stats.get("total_applications", 0),
        help="Total number of applications tracked"
    )

with col3:
    status_counts = stats.get("status_counts", {})
    interview_count = status_counts.get("interview", 0)
    st.metric(
        "Interviews",
        interview_count,
        help="Applications that reached interview stage"
    )

with col4:
    offer_count = status_counts.get("offer", 0)
    st.metric(
        "Offers",
        offer_count,
        help="Job offers received"
    )

# Response Rate
if stats.get("total_applications", 0) > 0:
    response_rate = (status_counts.get("interview", 0) + status_counts.get("offer", 0)) / stats["total_applications"]
    st.info(f"📊 Response Rate: {response_rate:.1%} (Applications leading to interview or offer)")

st.markdown("---")

# Two-column layout for charts
col1, col2 = st.columns(2)

with col1:
    # Application Status Breakdown (Pie Chart)
    st.subheader("📋 Application Status Breakdown")

    if status_counts and sum(status_counts.values()) > 0:
        fig = go.Figure(data=[go.Pie(
            labels=[k.title() for k in status_counts.keys()],
            values=list(status_counts.values()),
            hole=.3
        )])

        fig.update_layout(
            height=400,
            margin=dict(l=20, r=20, t=30, b=20)
        )

        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No application data available yet.")

with col2:
    # Source Breakdown (Pie Chart)
    st.subheader("🔍 Job Source Distribution")

    source_counts = stats.get("source_counts", [])

    if source_counts:
        fig = go.Figure(data=[go.Pie(
            labels=[s["source"] for s in source_counts],
            values=[s["count"] for s in source_counts]
        )])

        fig.update_layout(
            height=400,
            margin=dict(l=20, r=20, t=30, b=20)
        )

        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No job source data available yet.")

st.markdown("---")

# Top Companies and Locations
col1, col2 = st.columns(2)

with col1:
    st.subheader("🏢 Top Companies")

    top_companies = stats.get("top_companies", [])

    if top_companies:
        companies_df = pd.DataFrame(top_companies)

        fig = px.bar(
            companies_df,
            x="count",
            y="company",
            orientation='h',
            labels={"count": "Number of Jobs", "company": "Company"},
            color="count",
            color_continuous_scale="Blues"
        )

        fig.update_layout(
            height=400,
            margin=dict(l=20, r=20, t=30, b=20),
            showlegend=False,
            yaxis={'categoryorder': 'total ascending'}
        )

        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No company data available yet.")

with col2:
    st.subheader("📍 Top Locations")

    top_locations = stats.get("top_locations", [])

    if top_locations:
        locations_df = pd.DataFrame(top_locations)

        fig = px.bar(
            locations_df,
            x="count",
            y="location",
            orientation='h',
            labels={"count": "Number of Jobs", "location": "Location"},
            color="count",
            color_continuous_scale="Greens"
        )

        fig.update_layout(
            height=400,
            margin=dict(l=20, r=20, t=30, b=20),
            showlegend=False,
            yaxis={'categoryorder': 'total ascending'}
        )

        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No location data available yet.")

st.markdown("---")

# Application Funnel
st.subheader("🔄 Application Funnel")

if status_counts:
    funnel_stages = ["Pending", "Applied", "Interview", "Offer"]
    funnel_counts = [
        status_counts.get("pending", 0),
        status_counts.get("applied", 0),
        status_counts.get("interview", 0),
        status_counts.get("offer", 0)
    ]

    fig = go.Figure(go.Funnel(
        y=funnel_stages,
        x=funnel_counts,
        textinfo="value+percent initial",
        marker={"color": ["#636EFA", "#00CC96", "#FFA15A", "#19D3F3"]}
    ))

    fig.update_layout(
        height=400,
        margin=dict(l=50, r=50, t=50, b=50)
    )

    st.plotly_chart(fig, use_container_width=True)

    # Calculate conversion rates
    col1, col2, col3 = st.columns(3)

    with col1:
        if status_counts.get("pending", 0) > 0:
            pending_to_applied = status_counts.get("applied", 0) / status_counts["pending"] * 100
            st.metric("Pending → Applied", f"{pending_to_applied:.1f}%")

    with col2:
        if status_counts.get("applied", 0) > 0:
            applied_to_interview = status_counts.get("interview", 0) / status_counts["applied"] * 100
            st.metric("Applied → Interview", f"{applied_to_interview:.1f}%")

    with col3:
        if status_counts.get("interview", 0) > 0:
            interview_to_offer = status_counts.get("offer", 0) / status_counts["interview"] * 100
            st.metric("Interview → Offer", f"{interview_to_offer:.1f}%")

else:
    st.info("No application funnel data available yet.")

st.markdown("---")

# Recent Activity
st.subheader("🕒 Recent Activity")

col1, col2 = st.columns(2)

with col1:
    st.markdown("### 📋 Latest Jobs")

    recent_jobs = stats.get("recent_jobs", [])

    if recent_jobs:
        for job in recent_jobs[:5]:
            match_score = job.get("match_score", 0)
            if match_score >= 0.8:
                score_color = "🟢"
            elif match_score >= 0.6:
                score_color = "🟡"
            else:
                score_color = "🔴"

            st.markdown(f"""
            {score_color} **{job.get('title', 'Unknown')}** at {job.get('company', 'Unknown')}
            <br>Match: {match_score:.1%} | Fetched: {job.get('fetched_at', '')[:10]}
            """, unsafe_allow_html=True)
            st.markdown("---")
    else:
        st.info("No recent jobs. Go to **🔍 Job Search** to fetch jobs.")

with col2:
    st.markdown("### 📝 Recent Applications")

    recent_applications = stats.get("recent_applications", [])

    if recent_applications:
        for app in recent_applications[:5]:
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

            st.markdown(f"""
            {emoji} Application #{app.get('id', 'Unknown')}
            <br>Status: {status.title()} | Created: {app.get('created_at', '')[:10]}
            """, unsafe_allow_html=True)
            st.markdown("---")
    else:
        st.info("No applications yet. Start by marking jobs as applied!")

st.markdown("---")

# Insights and Recommendations
st.subheader("💡 Insights & Recommendations")

# Generate insights based on data
insights = []

# Check application rate
if stats.get("total_jobs_30_days", 0) > 0 and stats.get("total_applications", 0) > 0:
    app_rate = stats["total_applications"] / stats["total_jobs_30_days"]
    if app_rate < 0.1:
        insights.append("📊 You're applying to less than 10% of jobs found. Consider applying to more positions.")
    elif app_rate > 0.5:
        insights.append("🎯 Great! You're actively applying to jobs. Keep up the momentum!")

# Check response rate
if stats.get("total_applications", 0) > 0:
    response_rate = (status_counts.get("interview", 0) + status_counts.get("offer", 0)) / stats["total_applications"]
    if response_rate < 0.1:
        insights.append("💼 Low response rate detected. Consider customizing your resumes more or targeting better-matched jobs.")
    elif response_rate > 0.2:
        insights.append("🌟 Excellent response rate! Your applications are standing out.")

# Check if using resume customization
if stats.get("total_applications", 0) > 0:
    insights.append("📄 Using AI-powered resume customization can improve your response rate significantly!")

# Check interview to offer conversion
if status_counts.get("interview", 0) > 0:
    interview_to_offer = status_counts.get("offer", 0) / status_counts["interview"]
    if interview_to_offer < 0.2:
        insights.append("🎤 Focus on interview preparation to improve your offer conversion rate.")
    elif interview_to_offer > 0.3:
        insights.append("🏆 Strong interview performance! Keep doing what you're doing.")

# Display insights
if insights:
    for insight in insights:
        st.info(insight)
else:
    st.info("""
    📊 **Get Started:**
    1. Configure your preferences
    2. Fetch jobs from multiple sources
    3. Review and apply to top matches
    4. Track your applications

    Once you have more data, personalized insights will appear here!
    """)

st.markdown("---")

# Summary Statistics Table
st.subheader("📋 Summary Statistics")

summary_data = {
    "Metric": [
        "Total Jobs (30 days)",
        "Total Applications",
        "Pending",
        "Applied",
        "Interviews",
        "Offers",
        "Rejected",
        "Declined"
    ],
    "Count": [
        stats.get("total_jobs_30_days", 0),
        stats.get("total_applications", 0),
        status_counts.get("pending", 0),
        status_counts.get("applied", 0),
        status_counts.get("interview", 0),
        status_counts.get("offer", 0),
        status_counts.get("rejected", 0),
        status_counts.get("declined", 0)
    ]
}

summary_df = pd.DataFrame(summary_data)
st.dataframe(summary_df, use_container_width=True, hide_index=True)

# Export dashboard data
st.markdown("---")
col1, col2, col3 = st.columns([2, 1, 2])

with col2:
    if st.button("📥 Export Dashboard Data", use_container_width=True):
        # Create comprehensive export
        export_data = {
            "Generated": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "Total Jobs (30 days)": stats.get("total_jobs_30_days", 0),
            "Total Applications": stats.get("total_applications", 0),
            "Status Breakdown": status_counts,
            "Top Companies": top_companies[:5],
            "Top Locations": top_locations[:5],
            "Source Distribution": source_counts
        }

        import json
        json_data = json.dumps(export_data, indent=2)

        st.download_button(
            label="⬇️ Download JSON",
            data=json_data,
            file_name=f"dashboard_export_{datetime.now().strftime('%Y%m%d')}.json",
            mime="application/json"
        )

# Tips
st.markdown("---")
st.subheader("💡 Tips for Job Search Success")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    **Strategy:**
    - Apply to 10-20 jobs per week
    - Focus on quality over quantity
    - Customize each resume
    - Follow up after 1 week
    """)

with col2:
    st.markdown("""
    **Optimization:**
    - Track which sources work best
    - Note which keywords get responses
    - Analyze your conversion rates
    - Adjust preferences accordingly
    """)

with col3:
    st.markdown("""
    **Organization:**
    - Update status immediately
    - Add detailed notes
    - Set reminders for follow-ups
    - Keep all materials organized
    """)
