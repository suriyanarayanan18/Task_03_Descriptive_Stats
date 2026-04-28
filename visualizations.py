import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import seaborn as sns

sns.set_style("whitegrid")


# ---- Load all three datasets ----
print("Loading datasets...")
ads = pd.read_csv("2024_fb_ads_president_scored_anon.csv", low_memory=False)
posts = pd.read_csv("2024_fb_posts_president_scored_anon.csv", low_memory=False)
tweets = pd.read_csv("2024_tw_posts_president_scored_anon.csv", low_memory=False)
print(f"Ads: {len(ads)} rows | Posts: {len(posts)} rows | Tweets: {len(tweets)} rows")


# ---- Chart 1: Dataset size comparison ----
print("Creating Chart 1: Dataset sizes...")

fig, ax = plt.subplots(figsize=(8, 5))
datasets = ["Facebook Ads", "Facebook Posts", "Twitter/X Posts"]
sizes = [len(ads), len(posts), len(tweets)]
bars = ax.bar(datasets, sizes, color=["steelblue", "#ED7D31", "#A5A5A5"])

for bar in bars:
    height = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2, height + 500,
            f"{int(height):,}", ha="center", fontsize=11)

ax.set_ylabel("Number of Records")
ax.set_title("Dataset Sizes: 2024 Election Social Media Data", fontsize=14, fontweight="bold")
ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda x, p: f"{int(x):,}"))
plt.tight_layout()
plt.savefig("visualizations/dataset_sizes.png", dpi=150)
plt.close()
print("  Saved: visualizations/dataset_sizes.png")


# ---- Chart 2: Topic comparison across platforms ----
print("Creating Chart 2: Topic comparison across platforms...")

topic_cols = [c for c in ads.columns if "topic_" in c and "_illuminating" in c]
# find matching columns in other datasets
common_topics = [c for c in topic_cols if c in posts.columns and c in tweets.columns]

ads_means = [ads[c].mean() for c in common_topics]
posts_means = [posts[c].mean() for c in common_topics]
tweets_means = [tweets[c].mean() for c in common_topics]

# clean up labels
labels = [c.replace("_topic_illuminating", "").replace("_", " ").title() for c in common_topics]

fig, ax = plt.subplots(figsize=(12, 6))
x = range(len(labels))
width = 0.25

ax.bar([i - width for i in x], ads_means, width, label="FB Ads", color="steelblue")
ax.bar(x, posts_means, width, label="FB Posts", color="#ED7D31")
ax.bar([i + width for i in x], tweets_means, width, label="Twitter", color="#A5A5A5")

ax.set_ylabel("Mean (proportion of posts)")
ax.set_title("Topic Distribution Across Platforms", fontsize=14, fontweight="bold")
ax.set_xticks(x)
ax.set_xticklabels(labels, rotation=45, ha="right", fontsize=9)
ax.legend()
plt.tight_layout()
plt.savefig("visualizations/topic_comparison.png", dpi=150)
plt.close()
print("  Saved: visualizations/topic_comparison.png")


# ---- Chart 3: Facebook Posts engagement by type ----
print("Creating Chart 3: FB Posts engagement by type...")

posts_with_type = posts.dropna(subset=["Type"])
engagement_by_type = posts_with_type.groupby("Type")[["Likes", "Comments", "Shares"]].mean()
engagement_by_type = engagement_by_type.sort_values("Likes", ascending=False).head(6)

fig, ax = plt.subplots(figsize=(10, 6))
engagement_by_type.plot(kind="barh", ax=ax, color=["steelblue", "#ED7D31", "#A5A5A5"])

ax.set_xlabel("Average Count")
ax.set_title("Average Engagement by Post Type (Facebook)", fontsize=14, fontweight="bold")
ax.legend(title="Metric")
plt.tight_layout()
plt.savefig("visualizations/fb_engagement_by_type.png", dpi=150)
plt.close()
print("  Saved: visualizations/fb_engagement_by_type.png")


# ---- Chart 4: Twitter engagement distribution ----
print("Creating Chart 4: Twitter engagement distribution...")

fig, ax = plt.subplots(figsize=(10, 5))
tweets_capped = tweets["likeCount"][tweets["likeCount"] <= 20000]
ax.hist(tweets_capped, bins=50, color="steelblue", edgecolor="white")

ax.set_xlabel("Like Count")
ax.set_ylabel("Number of Tweets")
ax.set_title("Distribution of Twitter Likes (capped at 20,000)", fontsize=14, fontweight="bold")
ax.xaxis.set_major_formatter(ticker.FuncFormatter(lambda x, p: f"{int(x):,}"))
plt.tight_layout()
plt.savefig("visualizations/twitter_likes_distribution.png", dpi=150)
plt.close()
print("  Saved: visualizations/twitter_likes_distribution.png")


# ---- Chart 5: Message type comparison across platforms ----
print("Creating Chart 5: Message type comparison...")

msg_cols = ["advocacy_msg_type_illuminating", "issue_msg_type_illuminating",
            "attack_msg_type_illuminating", "image_msg_type_illuminating",
            "cta_msg_type_illuminating"]

ads_msg = [ads[c].mean() for c in msg_cols]
posts_msg = [posts[c].mean() for c in msg_cols]
tweets_msg = [tweets[c].dropna().mean() for c in msg_cols]

labels = ["Advocacy", "Issue", "Attack", "Image", "CTA"]

fig, ax = plt.subplots(figsize=(10, 6))
x = range(len(labels))
width = 0.25

ax.bar([i - width for i in x], ads_msg, width, label="FB Ads", color="steelblue")
ax.bar(x, posts_msg, width, label="FB Posts", color="#ED7D31")
ax.bar([i + width for i in x], tweets_msg, width, label="Twitter", color="#A5A5A5")

ax.set_ylabel("Mean (proportion)")
ax.set_title("Message Type Distribution Across Platforms", fontsize=14, fontweight="bold")
ax.set_xticks(x)
ax.set_xticklabels(labels)
ax.legend()
plt.tight_layout()
plt.savefig("visualizations/message_type_comparison.png", dpi=150)
plt.close()
print("  Saved: visualizations/message_type_comparison.png")

print("\nAll visualizations saved to visualizations/ folder.")