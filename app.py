import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="YouTube Analytics Intelligence Dashboard",
    page_icon="📊",
    layout="wide"
)

@st.cache_data
def load_data():
    df = pd.read_csv("data.csv", nrows=5000)

    # Convert date
    df["publish_date"] = pd.to_datetime(df["publish_date"], dayfirst=True, errors="coerce")

    # Remove rows where views are 0 or missing
    df = df[df["views"] > 0].copy()

    # Feature engineering
    df["engagement_rate"] = ((df["likes"] + df["comment_count"]) / df["views"]) * 100
    df["viral_score"] = (
        df["views"] * 0.5 +
        df["likes"] * 0.3 +
        df["comment_count"] * 0.15 -
        df["dislikes"] * 0.05
    )

    return df


df = load_data()

# ---------------- Title ----------------
st.title("📊 YouTube Analytics Intelligence Dashboard")
st.caption("Data-driven insights into YouTube trends, engagement, and viral performance")

# ---------------- Sidebar ----------------
st.sidebar.header("Filters")

selected_country = st.sidebar.multiselect(
    "Country",
    sorted(df["publish_country"].dropna().unique()),
    default=[]
)

selected_day = st.sidebar.multiselect(
    "Published Day",
    sorted(df["published_day_of_week"].dropna().unique()),
    default=[]
)

title_search = st.sidebar.text_input("Search video title")

filtered_df = df.copy()

if selected_country:
    filtered_df = filtered_df[filtered_df["publish_country"].isin(selected_country)]

if selected_day:
    filtered_df = filtered_df[filtered_df["published_day_of_week"].isin(selected_day)]

if title_search:
    filtered_df = filtered_df[
        filtered_df["title"].str.contains(title_search, case=False, na=False)
    ]

if filtered_df.empty:
    st.warning("No data found for selected filters.")
    st.stop()

# ---------------- KPI Metrics ----------------
total_videos = len(filtered_df)
total_views = int(filtered_df["views"].sum())
avg_views = int(filtered_df["views"].mean())
avg_engagement = filtered_df["engagement_rate"].mean()
top_country = filtered_df["publish_country"].mode()[0]
best_day = filtered_df.groupby("published_day_of_week")["views"].mean().idxmax()
top_channel_name = filtered_df.groupby("channel_title")["views"].sum().idxmax()
most_viewed_video = filtered_df.sort_values(by="views", ascending=False).iloc[0]["title"]

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Videos", f"{total_videos:,}")
k2.metric("Total Views", f"{total_views:,}")
k3.metric("Avg Views", f"{avg_views:,}")
k4.metric("Avg Engagement", f"{avg_engagement:.2f}%")
k5.metric("Top Country", top_country)

st.markdown("---")

# ---------------- Executive Summary ----------------
st.markdown("### 📌 Executive Summary")

c1, c2 = st.columns(2)
with c1:
    st.success(f"📈 Best Day to Publish: **{best_day}**")
with c2:
    st.success(f"🌍 Top Country: **{top_country}**")

c3, c4 = st.columns(2)
with c3:
    st.info(f"🔥 Top Channel: **{top_channel_name}**")
with c4:
    short_title = most_viewed_video[:60] + "..." if len(most_viewed_video) > 60 else most_viewed_video
    st.info(f"🎥 Most Viewed Video: **{short_title}**")

st.markdown("---")

# ---------------- Download Button ----------------
st.download_button(
    label="📥 Download Filtered Data",
    data=filtered_df.to_csv(index=False),
    file_name="filtered_youtube_data.csv",
    mime="text/csv"
)

st.markdown("---")

# ---------------- Tabs ----------------
tab1, tab2, tab3, tab4 = st.tabs(
    ["Overview", "Channel Analysis", "Video Explorer", "Insights"]
)

# ================= TAB 1 =================
with tab1:
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Views Trend Over Time")

        trend_df = filtered_df.copy()
        trend_df = trend_df.dropna(subset=["publish_date"])
        trend_df = trend_df.groupby(trend_df["publish_date"].dt.date)["views"].sum().reset_index()

        fig_trend = px.line(
            trend_df,
            x="publish_date",
            y="views",
            title="Total Views Over Time"
        )
        st.plotly_chart(fig_trend, use_container_width=True)

    with col2:
        st.subheader("Top 10 Channels by Views")

        top_channels = (
            filtered_df.groupby("channel_title")["views"]
            .sum()
            .sort_values(ascending=False)
            .head(10)
            .reset_index()
        )

        fig_channels = px.bar(
            top_channels,
            x="views",
            y="channel_title",
            orientation="h",
            title="Top Channels by Views",
            labels={"views": "Views", "channel_title": "Channel"}
        )
        st.plotly_chart(fig_channels, use_container_width=True)

    col3, col4 = st.columns(2)

    with col3:
        st.subheader("Country Distribution")

        country_counts = (
            filtered_df["publish_country"]
            .value_counts()
            .head(10)
            .reset_index()
        )
        country_counts.columns = ["publish_country", "count"]

        fig_country = px.pie(
            country_counts,
            values="count",
            names="publish_country",
            title="Top Countries by Video Count"
        )
        st.plotly_chart(fig_country, use_container_width=True)

    with col4:
        st.subheader("Views vs Likes")

        fig_scatter = px.scatter(
            filtered_df,
            x="views",
            y="likes",
            size="comment_count",
            color="publish_country",
            hover_data=["title", "channel_title"],
            title="Views vs Likes Bubble Chart"
        )
        st.plotly_chart(fig_scatter, use_container_width=True)

    st.subheader("Top Categories")

    top_categories = (
        filtered_df["category_id"]
        .value_counts()
        .head(10)
        .reset_index()
    )
    top_categories.columns = ["category", "count"]

    fig_cat = px.bar(
        top_categories,
        x="category",
        y="count",
        title="Top Video Categories"
    )
    st.plotly_chart(fig_cat, use_container_width=True)

# ================= TAB 2 =================
with tab2:
    st.subheader("Channel Performance Analysis")

    channel_list = sorted(filtered_df["channel_title"].dropna().unique())
    selected_channel = st.selectbox("Select a Channel", channel_list)

    channel_df = filtered_df[filtered_df["channel_title"] == selected_channel]

    c1, c2, c3 = st.columns(3)
    c1.metric("Videos", len(channel_df))
    c2.metric("Total Views", f"{int(channel_df['views'].sum()):,}")
    c3.metric("Avg Likes", f"{int(channel_df['likes'].mean()):,}")

    st.markdown("#### Top Videos from Selected Channel")
    top_channel_videos = channel_df[
        ["title", "views", "likes", "comment_count", "engagement_rate", "viral_score"]
    ].sort_values(by="views", ascending=False).head(10)

    st.dataframe(top_channel_videos, use_container_width=True)

    channel_trend = (
        channel_df.dropna(subset=["publish_date"])
        .groupby(channel_df["publish_date"].dt.date)["views"]
        .sum()
        .reset_index()
    )
    channel_trend.columns = ["publish_date", "views"]

    fig_channel_trend = px.line(
        channel_trend,
        x="publish_date",
        y="views",
        title=f"Views Trend for {selected_channel}"
    )
    st.plotly_chart(fig_channel_trend, use_container_width=True)

# ================= TAB 3 =================
with tab3:
    st.subheader("Video Explorer")

    explorer_df = filtered_df[
        [
            "title",
            "channel_title",
            "publish_country",
            "published_day_of_week",
            "views",
            "likes",
            "comment_count",
            "dislikes",
            "engagement_rate",
            "viral_score"
        ]
    ].sort_values(by="viral_score", ascending=False)

    st.dataframe(explorer_df, use_container_width=True)

    st.subheader("🔥 Top Viral Videos")
    viral_videos = filtered_df.sort_values(by="viral_score", ascending=False).head(10)

    st.dataframe(
        viral_videos[
            ["title", "channel_title", "views", "likes", "engagement_rate", "viral_score"]
        ],
        use_container_width=True
    )

# ================= TAB 4 =================
with tab4:
    st.subheader("Auto Insights")

    highest_engagement_country = (
        filtered_df.groupby("publish_country")["engagement_rate"].mean().idxmax()
    )

    st.info(f"Best publishing day based on average views: **{best_day}**")
    st.info(f"Top performing channel by total views: **{top_channel_name}**")
    st.info(f"Country with highest average engagement rate: **{highest_engagement_country}**")
    st.info(f"Most viewed video in filtered data: **{most_viewed_video}**")

    insight_df = pd.DataFrame({
        "Insight": [
            "Best Publishing Day",
            "Top Channel",
            "Highest Engagement Country",
            "Most Viewed Video",
            "Top Country by Count",
            "Average Engagement Rate"
        ],
        "Value": [
            best_day,
            top_channel_name,
            highest_engagement_country,
            most_viewed_video,
            top_country,
            f"{avg_engagement:.2f}%"
        ]
    })

    st.table(insight_df)