# Cross-Dataset Comparison

## Shared Columns

All three datasets share the same set of illuminating classification columns. These include message type flags (advocacy, issue, attack, image, CTA), topic flags (economy, health, immigration, etc.), and metadata flags (scam, election integrity, incivility, freefair, fraud). The `illuminating_scored_message` column also appears across all three but contains hashed content that is not directly comparable.

These shared columns allow direct comparison of how political messaging differs across paid ads, organic Facebook posts, and Twitter activity.

## Platform-Specific Columns

Facebook Ads has ad-specific columns: estimated_spend, estimated_impressions, estimated_audience_size, delivery_by_region, demographic_distribution, publisher_platforms, bylines, and currency. These reflect the paid nature of the data.

Facebook Posts has engagement metrics: Likes, Comments, Shares, Love, Wow, Haha, Sad, Angry, Care, Post Views, Total Views. It also includes Page Category and post Type (Link, Photo, Video, etc.). These reflect organic audience interaction.

Twitter/X Posts has its own engagement metrics: retweetCount, replyCount, likeCount, quoteCount, viewCount, bookmarkCount. It also includes boolean flags (isReply, isRetweet, isQuote) and metadata like source (Twitter Web App, iPhone, etc.) and lang.

## Key Findings from Cross-Platform Comparison

### Advocacy is consistent, CTA is not

Advocacy messaging appears at roughly the same rate across all three platforms (54-56%). This suggests that regardless of whether content is paid or organic, roughly half of political social media activity is promotional in nature.

However, call-to-action (CTA) messaging shows a stark difference. Facebook Ads have a CTA rate of 57.3%, while Facebook Posts drop to 13.3% and Twitter drops to 11%. This makes sense: ads are designed to drive specific actions (donate, sign up, vote), while organic posts and tweets serve broader communication purposes.

### Issue and attack messaging differ by platform

Issue-based messaging is highest on Twitter (50.8%) compared to Facebook Posts (46%) and Facebook Ads (38.2%). Twitter's format seems to encourage more issue-focused content, possibly because the brevity of tweets pushes toward topic-driven messaging.

Attack messaging is also highest on Twitter (30.8%) and lowest on Facebook Posts (21.7%), with Facebook Ads in between (27.2%). This aligns with the general perception that Twitter political discourse tends to be more combative.

### Topic distribution varies across platforms

The economy is the dominant topic on Twitter (16%) but ranks lower on Facebook Ads (12.2%) and Facebook Posts (9%). Immigration is discussed more on Twitter (6.5%) than on either Facebook format (3.4-4.1%). Health topics are more prominent in Facebook Ads (10.9%) than on Twitter (5.6%) or Facebook Posts (4.9%).

Facebook Ads lean more heavily into health and social/cultural topics, likely because these are effective topics for targeted ad campaigns. Twitter leans toward economy and immigration, which are more suited to short-form public debate.

### Engagement patterns

Facebook Posts and Twitter have fundamentally different engagement models. On Facebook, the median post gets 139 Likes, 48 Comments, and 21 Shares. On Twitter, the median tweet gets 1,406 Likes, 131 Replies, and 333 Retweets. Twitter engagement numbers are significantly higher, though this likely reflects differences in how the platforms surface political content rather than genuine audience size differences.

Live Video posts on Facebook generate dramatically more engagement than any other post type, with average Likes of 8,000+ and Comments of 14,000+. This suggests that video content significantly outperforms static posts in political communication on Facebook.

### Dataset scale

The three datasets differ dramatically in size: 246,745 Facebook Ads, 19,009 Facebook Posts, and 27,304 Twitter Posts. The ads dataset is over 10x larger than either organic dataset, reflecting the volume of paid political advertising relative to organic campaign activity in this collection.

# Reflection: Building a Generalized Analysis System

## How Much Milestone A Code Could I Reuse?

Almost all of it. Because I built the Milestone A scripts with sys.argv support and dynamic type detection from the start, the transition to Milestone B was mostly about removing assumptions rather than adding code. The main changes were:

In the pure Python script, I added boolean type detection for Twitter's TRUE/FALSE columns and made the grouping column selection dynamic instead of hardcoding page_id. The stats functions, type inference, and output formatting transferred directly.

In the Pandas script, I added low_memory=False to read_csv for the larger files and added boolean column handling. Everything else worked as-is.

In the Polars script, I added ignore_errors=True to handle mixed-type columns in the Posts dataset and expanded the numeric type list to include more Polars dtypes. The core logic was unchanged.

## What Strategies Made the Code Dataset-Agnostic?

Three main strategies:

First, dynamic type detection. Instead of hardcoding which columns are numeric or categorical, the scripts infer types from the data itself. The pure Python version samples 200 values and checks if they parse as numbers, booleans, or dates. Pandas and Polars use their built-in dtype systems.

Second, dynamic grouping. The find_group_columns function looks for columns with "id" in the name plus known useful columns like "source" or "Page Category". This means the same function finds page_id in the ads data, Facebook_Id in the posts data, and id in the Twitter data without any conditionals.

Third, accepting the filename as a command-line argument. No file paths are hardcoded anywhere. The same script processes all three datasets by changing only the argument.

## Did the Platforms Tell the Same Story?

Not entirely. Advocacy messaging was consistent across all three (54-56%), suggesting this is a baseline behavior of political social media. But the differences were more interesting than the similarities.

Facebook Ads had the highest CTA rate (57%), which makes sense since ads are designed to drive specific actions. Twitter had the highest attack rate (31%) and issue rate (51%), consistent with its reputation for more combative political discourse. Facebook Posts fell in between on most measures.

Topic distribution also varied. Economy dominated on Twitter. Health and social/cultural topics were more prominent in Facebook Ads. These differences likely reflect both platform culture and the strategic choices campaigns make about where to spend on which messages.

## How Has My Opinion of the Three Approaches Evolved?

After three tasks, my perspective has shifted. Pure Python is valuable for learning but impractical for production work. The grouped analysis in particular was painful: manually building dictionaries of row groups and looping through each one took dozens of lines of code that Pandas and Polars each handle in one line.

Pandas remains the most approachable for daily work. Its documentation is extensive and its API is intuitive for anyone who has worked with data tables before. The implicit behaviors (silent type coercion, NaN handling, default sample std dev) can be surprising, but they are well-documented once you know to look.

Polars surprised me positively. It was faster than Pandas on every dataset, and its strict typing caught potential issues that Pandas would have silently worked around. The expression-based syntax took getting used to, but it produces more explicit code. For larger datasets or performance-critical work, I would choose Polars over Pandas.

## If I Handed This to a Colleague

If someone needed to analyze a completely different dataset (say, a public health survey), they would need to change very little. The type detection, stats computation, and output formatting would work as-is. They might need to adjust find_group_columns if their grouping columns do not contain "id" in the name. They might also need to handle new data types (like time series or geospatial data) that the current scripts do not detect. But the overall architecture would support this with minor additions, not rewrites.