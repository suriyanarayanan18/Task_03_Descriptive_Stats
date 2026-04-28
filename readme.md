# Task 03: Generalized Descriptive Statistics System

## Project Description

This project builds a generalized data analysis system that processes any CSV dataset using three approaches: pure Python (standard library only), Pandas, and Polars. The system was tested against three datasets from the 2024 U.S. Presidential election: Facebook Ads (246,745 rows), Facebook Posts (19,009 rows), and Twitter/X Posts (27,304 rows).

Each script dynamically detects column types, computes descriptive statistics, and performs grouped analysis without any dataset-specific hardcoding. The same script handles all three files without modification.

## Datasets

**Source:** [2024 Election Social Media Data (Google Drive)](https://drive.google.com/file/d/1Jq0fPb-tq76Ee_RtM58fT0_M3o-JDBwe/view)

The dataset files are not included in this repository. To run the scripts:

1. Download the three CSV files from the link above
2. Place them in the root directory of this project:
   - `2024_fb_ads_president_scored_anon.csv`
   - `2024_fb_posts_president_scored_anon.csv`
   - `2024_tw_posts_president_scored_anon.csv`

## How to Run

Install dependencies:

```bash
pip install -r requirements.txt
```

Each script accepts a CSV filename as a command-line argument:

```bash
python pure_python_stats.py 2024_fb_ads_president_scored_anon.csv
python pandas_stats.py 2024_fb_posts_president_scored_anon.csv
python polars_stats.py 2024_tw_posts_president_scored_anon.csv
```

### Visualizations

```bash
python visualizations.py
```

Charts are saved to the `visualizations/` folder.

## Key Findings

- Advocacy messaging appears at roughly the same rate (54-56%) across all three platforms.
- CTA is dominant in Facebook Ads (57%) but rare in organic posts (13%) and tweets (11%).
- Attack messaging is highest on Twitter (31%) and lowest in Facebook Posts (22%).
- Economy is the top topic on Twitter (16%), while health dominates Facebook Ads (11%).
- Live Video posts on Facebook generate dramatically more engagement than any other format.
- Twitter engagement numbers (median 1,406 likes) are significantly higher than Facebook Posts (median 139 likes).

For the reflection on approaches, see [cross-datset comparison and reflections.md](cross-datset comparison and reflections.md).
