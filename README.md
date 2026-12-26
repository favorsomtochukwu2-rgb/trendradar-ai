# TrendRadar AI MVP

A beginner-friendly personal trend discovery and content drafting app.

## What it does
- Fetches Google Trends RSS feeds for Nigeria, US, UK and India.
- Classifies topics against five creator content pillars.
- Calculates a transparent heuristic opportunity score.
- Creates editable content hooks, outlines and captions.
- Accepts manually observed topics from TikTok, X, Instagram and Facebook.
- Exports trends and saved content ideas as CSV.

## Important limitations
- Google Trends search interest is not social-platform views or engagement.
- The score is a ranking heuristic, not a calibrated probability of future virality.
- The first content generator is rules-based and does not use a paid AI API.
- Data and saved ideas are temporary in the first MVP. Export CSV files to keep them.
- Platform APIs and permissions must be added separately for direct social data.

## Run locally
1. Install Python 3.10 or newer.
2. Run: `pip install -r requirements.txt`
3. Run: `streamlit run app.py`

## Deploy free using GitHub and Streamlit Community Cloud
1. Create a GitHub account.
2. Create a new public repository named `trendradar-ai`.
3. Upload `app.py` and `requirements.txt` to the repository root.
4. Open https://share.streamlit.io/ and sign in with GitHub.
5. Choose the repository, branch `main`, and file `app.py`.
6. Deploy.

## Phone-only workflow
Use your Android browser in desktop mode if the GitHub or Streamlit pages are cramped.
You can upload the two files directly from your phone. No terminal is required for cloud deployment.
