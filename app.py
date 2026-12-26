import streamlit as st
import pandas as pd
import requests
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from urllib.parse import quote
import re

st.set_page_config(page_title="TrendRadar AI", page_icon="📡", layout="wide")

PILLARS = [
    "Graphic design",
    "AI and automation",
    "Content creation",
    "Digital skills and education",
    "Personal branding and growth",
]

FEEDS = {
    "Nigeria": "https://trends.google.com/trending/rss?geo=NG",
    "United States": "https://trends.google.com/trending/rss?geo=US",
    "United Kingdom": "https://trends.google.com/trending/rss?geo=GB",
    "India": "https://trends.google.com/trending/rss?geo=IN",
}

KEYWORDS = {
    "Graphic design": ["design", "canva", "photoshop", "logo", "poster", "branding", "font"],
    "AI and automation": ["ai", "artificial intelligence", "chatgpt", "automation", "robot", "gemini", "claude", "openai"],
    "Content creation": ["tiktok", "instagram", "youtube", "creator", "video", "reels", "editing", "viral", "content"],
    "Digital skills and education": ["student", "school", "education", "course", "learn", "skill", "exam", "teacher", "tech"],
    "Personal branding and growth": ["business", "entrepreneur", "career", "motivation", "success", "personal brand", "money", "productivity"],
}

def classify_topic(topic):
    value = topic.lower()
    for pillar, words in KEYWORDS.items():
        if any(word in value for word in words):
            return pillar
    return "General / explore"

def fetch_feed(region, url):
    headers = {"User-Agent": "TrendRadarAI/1.0 (personal trend research app)"}
    response = requests.get(url, headers=headers, timeout=15)
    response.raise_for_status()
    root = ET.fromstring(response.content)
    rows = []
    for item in root.findall(".//item"):
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        traffic = (item.findtext("ht:approx_traffic", namespaces={"ht": "https://trends.google.com/trends/trendingsearches/daily"}) or "").strip()
        if not traffic:
            # Google may use a different namespace prefix; inspect children by local name.
            for child in item:
                if child.tag.split("}")[-1] == "approx_traffic":
                    traffic = (child.text or "").strip()
        if title:
            rows.append({
                "topic": title,
                "region": region,
                "source": "Google Trends RSS",
                "traffic": traffic or "Not supplied",
                "link": link,
                "pillar": classify_topic(title),
                "collected_at": datetime.now(timezone.utc).isoformat(timespec="minutes"),
            })
    return rows

def score_topic(topic, region, traffic, pillar):
    # Heuristic discovery score, not a measured probability of future virality.
    score = 35
    if traffic and traffic != "Not supplied":
        digits = re.sub(r"[^0-9]", "", traffic)
        if digits:
            volume = int(digits)
            score += min(25, max(0, volume / 10000))
    if region == "Nigeria":
        score += 12
    if pillar != "General / explore":
        score += 18
    if len(topic.split()) <= 5:
        score += 5
    return int(min(95, score))

def content_pack(topic, pillar, audience, format_choice, region):
    hook = f"What most people don't know about {topic}..."
    if pillar == "AI and automation":
        hook = f"Here is how {topic} could save you time and make your work easier."
    elif pillar == "Graphic design":
        hook = f"Let's explore what {topic} can teach us about better design."
    elif pillar == "Digital skills and education":
        hook = f"If you're a student or young professional, pay attention to {topic}."
    elif pillar == "Personal branding and growth":
        hook = f"One lesson about growth and opportunity from {topic}."
    elif pillar == "Content creation":
        hook = f"Creators, here's a content idea inspired by {topic}."

    script = (
        f"OPENING: {hook}\n\n"
        f"CONTEXT: Explain what {topic} is and why people are discussing it. "
        f"Use a current, verifiable example and avoid repeating unconfirmed claims.\n\n"
        f"VALUE: Share 2–3 practical lessons or steps relevant to {audience}.\n\n"
        f"TAKEAWAY: Explain what viewers can do with this information today.\n\n"
        f"CALL TO ACTION: Ask viewers to comment with their experience or the next topic they want explained."
    )
    caption = (
        f"{topic} is worth paying attention to. Here's what it could mean for {audience}. "
        f"Save this post and share your perspective in the comments."
    )
    return {
        "hook": hook,
        "script": script,
        "caption": caption,
        "format": format_choice,
        "hashtags": "#TrendRadar #DigitalSkills #LearnAndGrow",
        "region": region,
    }

if "manual_rows" not in st.session_state:
    st.session_state.manual_rows = []
if "saved_ideas" not in st.session_state:
    st.session_state.saved_ideas = []

st.title("📡 TrendRadar AI")
st.caption("Discover emerging topics. Find your angle. Create with purpose.")
st.info("MVP notice: Google Trends RSS is a search-interest signal, not direct TikTok, Instagram, Facebook or X view data. Scores are heuristic opportunity indicators, not guaranteed forecasts.")

with st.sidebar:
    st.header("Your creator profile")
    focus = st.multiselect("Content pillars", PILLARS, default=PILLARS)
    audience = st.selectbox("Primary audience", ["Nigerian young people", "Students", "Creators", "Small businesses", "Entrepreneurs", "General audience"])
    format_choice = st.selectbox("Preferred content format", ["Short video / Reel", "Carousel", "X thread", "Facebook post", "Tutorial"])
    st.divider()
    st.caption("TrendRadar AI • Personal Creator MVP")

tabs = st.tabs(["📊 Discover trends", "✍️ Content studio", "➕ Add a trend", "⭐ Saved ideas", "📥 Export"])

with tabs[0]:
    st.subheader("Trend discovery")
    chosen_regions = st.multiselect("Markets to scan", list(FEEDS.keys()), default=["Nigeria", "United States", "United Kingdom"])
    if st.button("🔄 Fetch latest trends", type="primary", use_container_width=True):
        collected = []
        errors = []
        progress = st.progress(0)
        for index, region in enumerate(chosen_regions):
            try:
                collected.extend(fetch_feed(region, FEEDS[region]))
            except Exception as exc:
                errors.append(f"{region}: {exc}")
            progress.progress((index + 1) / max(1, len(chosen_regions)))
        st.session_state.live_rows = collected
        st.session_state.feed_errors = errors
        st.session_state.last_fetch = datetime.now().strftime("%Y-%m-%d %H:%M")
    if "last_fetch" in st.session_state:
        st.caption(f"Last fetch attempted: {st.session_state.last_fetch}")
    for error in st.session_state.get("feed_errors", []):
        st.warning(f"Could not fetch a feed: {error}")

    live_rows = st.session_state.get("live_rows", [])
    all_rows = live_rows + st.session_state.manual_rows
    if all_rows:
        df = pd.DataFrame(all_rows)
        df["score"] = df.apply(lambda r: score_topic(r["topic"], r["region"], r.get("traffic", ""), r["pillar"]), axis=1)
        available_pillars = ["All"] + sorted(df["pillar"].dropna().unique().tolist())
        selected_pillar = st.selectbox("Filter by content pillar", available_pillars)
        if selected_pillar != "All":
            df = df[df["pillar"] == selected_pillar]
        df = df.sort_values("score", ascending=False)
        c1, c2, c3 = st.columns(3)
        c1.metric("Topics found", len(df))
        c2.metric("Markets represented", df["region"].nunique())
        c3.metric("Average opportunity score", round(df["score"].mean()) if len(df) else 0)
        st.dataframe(
            df[["topic", "region", "pillar", "traffic", "score", "source"]],
            use_container_width=True,
            hide_index=True
        )
        st.caption("Scores rank topics for further investigation. They do not represent a probability of going viral.")
        st.session_state.current_trends = df.to_dict("records")
    else:
        st.write("No trends loaded yet. Tap **Fetch latest trends** to try the live RSS feeds, or add a topic in the next tab.")
        st.write("If a feed is temporarily unavailable, you can still use the manual trend input and content studio.")

with tabs[1]:
    st.subheader("AI-assisted content studio")
    st.caption("This first version uses a free, rules-based drafting engine. It does not call a paid AI API.")
    options = [r["topic"] for r in st.session_state.get("current_trends", [])]
    topic = st.selectbox("Choose a discovered topic", ["Write my own topic"] + options)
    if topic == "Write my own topic":
        topic = st.text_input("Enter a topic")
    pillar = st.selectbox("Content pillar", PILLARS)
    if st.button("✨ Generate content package", type="primary"):
        if topic.strip():
            pack = content_pack(topic, pillar, audience, format_choice, "Nigeria + global")
            st.session_state.generated_pack = {"topic": topic, "pillar": pillar, **pack}
        else:
            st.warning("Enter or select a topic first.")
    if "generated_pack" in st.session_state:
        pack = st.session_state.generated_pack
        st.markdown("### " + pack["topic"])
        st.markdown("**Opening hook**")
        st.write(pack["hook"])
        st.markdown("**Video / post outline**")
        st.text_area("Editable script", pack["script"], height=190, key="edit_script")
        st.markdown("**Caption**")
        st.text_area("Editable caption", pack["caption"], height=90, key="edit_caption")
        st.markdown("**Suggested hashtags**")
        st.code(pack["hashtags"])
        if st.button("⭐ Save this content idea"):
            st.session_state.saved_ideas.append({
                "topic": pack["topic"],
                "pillar": pack["pillar"],
                "hook": pack["hook"],
                "script": st.session_state.get("edit_script", pack["script"]),
                "caption": st.session_state.get("edit_caption", pack["caption"]),
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M")
            })
            st.success("Idea saved for this session. Export it to keep a permanent copy.")

with tabs[2]:
    st.subheader("Add a trend manually")
    st.write("Use this when you spot a trend on TikTok, Instagram, Facebook or X.")
    with st.form("manual_trend_form"):
        manual_topic = st.text_input("Trend or topic")
        manual_region = st.selectbox("Market", ["Nigeria", "Africa", "Worldwide", "United States", "United Kingdom", "India"])
        manual_pillar = st.selectbox("Related content pillar", PILLARS + ["General / explore"])
        manual_source = st.selectbox("Where did you see it?", ["TikTok", "X", "Instagram", "Facebook", "Google Trends", "Other"])
        manual_evidence = st.text_input("Evidence (optional)", placeholder="e.g. rising comments, repeated posts, visible hashtag")
        submitted = st.form_submit_button("Add trend")
        if submitted:
            if manual_topic.strip():
                st.session_state.manual_rows.append({
                    "topic": manual_topic.strip(),
                    "region": manual_region,
                    "source": manual_source,
                    "traffic": manual_evidence or "Manually observed",
                    "link": "",
                    "pillar": manual_pillar,
                    "collected_at": datetime.now(timezone.utc).isoformat(timespec="minutes")
                })
                st.success("Trend added. Open Discover trends to see it.")
            else:
                st.error("Please enter a topic.")

with tabs[3]:
    st.subheader("Saved content ideas")
    if st.session_state.saved_ideas:
        st.dataframe(pd.DataFrame(st.session_state.saved_ideas), use_container_width=True, hide_index=True)
    else:
        st.write("Your saved ideas will appear here. Save a package from the Content studio.")

with tabs[4]:
    st.subheader("Export your work")
    rows = st.session_state.get("current_trends", [])
    if rows:
        csv = pd.DataFrame(rows).to_csv(index=False).encode("utf-8")
        st.download_button("⬇️ Download discovered trends (CSV)", csv, "trendradar_trends.csv", "text/csv")
    if st.session_state.saved_ideas:
        ideas_csv = pd.DataFrame(st.session_state.saved_ideas).to_csv(index=False).encode("utf-8")
        st.download_button("⬇️ Download saved content ideas (CSV)", ideas_csv, "trendradar_content_ideas.csv", "text/csv")
    st.caption("Export regularly. This MVP stores session data temporarily and does not yet have a permanent database.")
