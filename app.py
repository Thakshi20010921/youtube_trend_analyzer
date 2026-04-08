import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="YouTube Trend Analyzer",
    page_icon="📊",
    layout="wide"
)

# ---------- Load Data ----------
@st.cache_data
def load_data():
    df = pd.read_csv("data.csv", nrows=5000)
    df["engagement_rate"] = ((df["likes"] + df["comment_count"]) / df["views"]) * 100
    return df

df = load_data()

# ---------- Title ----------
st.title("📊 YouTube Trend Analyzer Dashboard")
st.markdown("Analyze video performance, audience engagement, and trending patterns.")

st.markdown("---")

# ---------- Sidebar ----------
st.sidebar.header("Filters")

selected_country = st.sidebar.selectbox(
    "Country",
    ["All"] + sorted(df["publish_country"].dropna().unique().tolist())
)

selected_day = st.sidebar.selectbox(
    "Published Day",
    ["All"] + sorted(df["published_day_of_week"].dropna().unique().tolist())
)

filtered_df = df.copy()

if selected_country != "All":
    filtered_df = filtered_df[filtered_df["publish_country"] == selected_country]

if selected_day != "All":
    filtered_df = filtered_df[filtered_df["published_day_of_week"] == selected_day]

# ---------- KPI Cards ----------
total_videos = len(filtered_df)
avg_views = int(filtered_df["views"].mean()) if total_videos > 0 else 0
avg_likes = int(filtered_df["likes"].mean()) if total_videos > 0 else 0
avg_engagement = filtered_df["engagement_rate"].mean() if total_videos > 0 else 0

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Videos", f"{total_videos:,}")
col2.metric("Average Views", f"{avg_views:,}")
col3.metric("Average Likes", f"{avg_likes:,}")
col4.metric("Avg Engagement Rate", f"{avg_engagement:.2f}%")

st.markdown("---")

# ---------- Row 1 ----------
col_left, col_right = st.columns(2)

with col_left:
    st.subheader("Top 10 Channels by Total Views")
    top_channels = (
        filtered_df.groupby("channel_title")["views"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .sort_values()
    )

    fig1 = px.bar(
        x=top_channels.values,
        y=top_channels.index,
        orientation="h",
        title="Top Channels by Views",
        labels={"x": "Views", "y": "Channel"}
    )
    st.plotly_chart(fig1, use_container_width=True)

with col_right:
    st.subheader("Average Views by Published Day")
    avg_views_day = (
        filtered_df.groupby("published_day_of_week")["views"]
        .mean()
        .sort_values(ascending=False)
    )

    fig2 = px.bar(
        x=avg_views_day.index,
        y=avg_views_day.values,
        title="Best Day to Publish",
        labels={"x": "Day", "y": "Average Views"}
    )
    st.plotly_chart(fig2, use_container_width=True)

# ---------- Row 2 ----------
col_left2, col_right2 = st.columns(2)

with col_left2:
    st.subheader("Views vs Likes")
    fig3 = px.scatter(
        filtered_df,
        x="views",
        y="likes",
        size="comment_count",
        color="publish_country",
        hover_data=["title", "channel_title"],
        title="Views vs Likes (Bubble Chart)"
    )
    st.plotly_chart(fig3, use_container_width=True)

with col_right2:
    st.subheader("Top 10 Countries by Video Count")
    top_countries = filtered_df["publish_country"].value_counts().head(10)

    fig4 = px.pie(
        values=top_countries.values,
        names=top_countries.index,
        title="Video Distribution by Country"
    )
    st.plotly_chart(fig4, use_container_width=True)

st.markdown("---")

# ---------- Table Section ----------
st.subheader("Top 10 Most Viewed Videos")
top_videos = filtered_df[
    ["title", "channel_title", "publish_country", "views", "likes", "comment_count", "engagement_rate"]
].sort_values(by="views", ascending=False).head(10)

st.dataframe(top_videos, use_container_width=True)

# ---------- Quick Insights ----------
st.markdown("---")
st.subheader("Quick Insights")

if total_videos > 0:
    best_day = avg_views_day.idxmax()
    top_channel = top_channels.idxmax()

    st.info(
        f"""
        **Best publishing day:** {best_day}  
        **Top performing channel:** {top_channel}  
        **Average engagement rate:** {avg_engagement:.2f}%
        """
    )
else:
    st.warning("No data available for the selected filters.")