import pandas as pd
import matplotlib.pyplot as plt

# Load data
df = pd.read_csv("data.csv", nrows=5000)

# Basic info
print("Dataset Shape:", df.shape)
print("\nColumns:")
print(df.columns)

# Create engagement rate
df["engagement_rate"] = ((df["likes"] + df["comment_count"]) / df["views"]) * 100

# Top 10 channels by total views
top_channels = df.groupby("channel_title")["views"].sum().sort_values(ascending=False).head(10)

plt.figure(figsize=(10, 6))
top_channels.plot(kind="bar")
plt.title("Top 10 Channels by Total Views")
plt.xlabel("Channel Title")
plt.ylabel("Total Views")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.show()

# Views vs Likes
plt.figure(figsize=(8, 6))
plt.scatter(df["views"], df["likes"], alpha=0.5)
plt.title("Views vs Likes")
plt.xlabel("Views")
plt.ylabel("Likes")
plt.tight_layout()
plt.show()

# Average views by published day
avg_views_day = df.groupby("published_day_of_week")["views"].mean().sort_values(ascending=False)

plt.figure(figsize=(10, 6))
avg_views_day.plot(kind="bar")
plt.title("Average Views by Published Day")
plt.xlabel("Day of Week")
plt.ylabel("Average Views")
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

# Top countries by video count
top_countries = df["publish_country"].value_counts().head(10)

plt.figure(figsize=(10, 6))
top_countries.plot(kind="bar")
plt.title("Top 10 Countries by Number of Videos")
plt.xlabel("Country")
plt.ylabel("Number of Videos")
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

# Top 5 most viewed videos
top_videos = df[["title", "channel_title", "views", "likes", "comment_count"]].sort_values(by="views", ascending=False).head(5)

print("\nTop 5 Most Viewed Videos:")
print(top_videos.to_string(index=False))