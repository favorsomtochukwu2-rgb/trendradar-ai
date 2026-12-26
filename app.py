import streamlit as st
import pandas as pd
import requests
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
import re

st.set_page_config(page_title="TrendRadar AI", page_icon="📡", layout="wide")

PILLARS = [
    "Graphic design", "AI and automation", "Content creation",
    "Digital skills and education", "Personal branding and growth"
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
    response = requests.get(url, headers={"User-Agent": "TrendRadarAI/2.0"}, timeout=20)
    response.raise_for_status()
    root = ET.fromstring(response.content)
    rows = []
    for item in root.findall(".//item"):
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        traffic = ""
        for child in item:
            if child.tag.split("}")[-1] == "approx_traffic":
                traffic = (child.text or "").strip()
        if title:
            rows.append({
                "topic": title, "region": region, "source": "Google Trends RSS",
                "traffic": traffic or "Not supplied", "link": link,
                "pillar": classify_topic(title),
                "collected_at": datetime.now(timezone.utc).isoformat(timespec="minutes")
            })
    return rows

def score_topic(topic, region, traffic, pillar):
    score = 35
    digits = re.sub(r"[^0-9]", "", str(traffic))
    if digits:
        score += min(25, int(digits) / 10000)
    if region == "Nigeria":
        score += 12
    if pillar != "General / explore":
        score += 18
    if len(topic.split()) <= 5:
        score += 5
    return int(min(95, score))

def make_content_pack(topic, pillar, audience, style, duration, platform):
    # Transparent, no-API writing framework. Prompts the creator to verify topic-specific facts.
    angles = {
        "Graphic design": ("Your design may be losing attention for one reason you haven't noticed.",
            "Show a weak design choice, explain why it hurts clarity, then demonstrate a better option."),
        "AI and automation": ("People are talking about this AI topic, but here's the part that matters in everyday life.",
            "Show one practical task, demonstrate the workflow, and explain what still needs human judgement."),
        "Content creation": ("Stop scrolling for a second. This creator lesson could change how you make your next video.",
            "Show the common creator mistake, demonstrate a stronger approach, then give viewers a repeatable tip."),
        "Digital skills and education": ("A lot of people want better opportunities, but they may be overlooking this skill.",
            "Connect the topic to a real learning or work situation, teach one actionable step, and give a small exercise."),
        "Personal branding and growth": ("Let me challenge one belief that keeps people from making progress.",
            "State the belief, explain its hidden cost, offer a practical alternative, and give viewers one action to try.")
    }
    hook, direction = angles.get(pillar, (
        "There is more to this trending topic than the headline. Let's unpack what actually matters.",
        "Give the audience context, a useful explanation, and one practical takeaway."
    ))
    hook = hook.replace("this AI topic", topic).replace("this trending topic", topic)
    seconds = int(duration.split()[0])
    beats = [
        ("0–3 seconds | Pattern interrupt", hook + " Don't introduce yourself first. Start directly with this line."),
        ("3–10 seconds | Make the problem real", f"Say: “Here's why {topic} matters to {audience}. If you've ever wondered how this affects your work, learning or everyday decisions, stay with me.”"),
        ("10–25 seconds | Explain in plain language", f"Say: “In simple terms, {topic} is something people are paying attention to. The important thing is to separate what we know from what people are merely claiming. Here's the key point: [insert a verified fact or example about {topic}].”"),
        ("25–40 seconds | Deliver practical value", f"Say: “So what can you actually do with this? First, [practical step one]. Second, [practical step two]. And third, [one mistake to avoid].”"),
        ("40–50 seconds | Make it memorable", f"Say: “The lesson is not just to follow {topic}. It's to understand it well enough to make a smarter decision or create something useful from it.”"),
        ("Final seconds | Invite participation", "Say: “What's your take? Would you try this, or do you see it differently? Tell me in the comments. I'll respond to the most interesting answers.”")
    ]
    if seconds < 40:
        beats = [beats[0], beats[1], beats[3], beats[5]]
    script = "\n\n".join(f"{heading}\n{line}" for heading, line in beats)
    shots = [
        "Shot 1: Vertical 9:16, camera at eye level, medium close-up. Look directly into the lens. Begin speaking immediately.",
        "Shot 2: Move slightly closer or change angle when introducing the problem. Add a large 3–6 word text overlay.",
        "Shot 3: Cut to a screen recording, example, demonstration or relevant B-roll while explaining the verified fact.",
        "Shot 4: Return to your face for the practical steps. Use fingers to count each point.",
        "Shot 5: Hold eye contact for the takeaway and final question. Leave a short pause after the question."
    ]
    edit = [
        "Remove dead air and long pauses, but keep natural delivery.",
        "Use readable burned-in subtitles. Highlight only key words, not every sentence.",
        "Change the visual every 2–4 seconds where it supports the explanation.",
        "Use a subtle background beat below the voice. Voice must remain clear.",
        "Show the hook as on-screen text in the first second; finish with the audience question."
    ]
    caption = (f"{topic}: here's the part worth understanding. I break it down into practical points "
               f"for {audience}. What do you think? Share your perspective below.")
    hashtags = "#TrendRadar #LearnSomethingNew #DigitalSkills #ContentCreator"
    return {
        "hook": hook, "script": script, "shots": "\n\n".join(shots),
        "editing": "\n".join(f"• {x}" for x in edit),
        "angle": direction, "caption": caption, "hashtags": hashtags,
        "platform": platform, "duration": duration
    }

def send_telegram(message):
    token = st.secrets.get("TELEGRAM_BOT_TOKEN", "")
    chat_id = st.secrets.get("TELEGRAM_CHAT_ID", "")
    if not token or not chat_id:
        return False, "Add TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID in Streamlit Secrets first."
    response = requests.post(
        f"https://api.telegram.org/bot{token}/sendMessage",
        data={"chat_id": chat_id, "text": message},
        timeout=20
    )
    response.raise_for_status()
    return True, "Telegram message sent."

if "manual_rows" not in st.session_state: st.session_state.manual_rows = []
if "saved_ideas" not in st.session_state: st.session_state.saved_ideas = []
if "live_rows" not in st.session_state: st.session_state.live_rows = []

st.title("📡 TrendRadar AI")
st.caption("Discover trends. Understand the opportunity. Create content people want to finish.")
st.info("Data note: Google Trends RSS reflects search interest, not social-platform views or engagement. The opportunity score is a heuristic, not a virality probability. Trend lifecycle and forecasts require repeated historical observations; this version does not invent them.")

with st.sidebar:
    st.header("Creator profile")
    focus = st.multiselect("Your content pillars", PILLARS, default=PILLARS)
    audience = st.selectbox("Primary audience", ["Nigerian young people", "Students", "Creators", "Small businesses", "Entrepreneurs", "General audience"])
    platform = st.selectbox("Target platform", ["TikTok", "Instagram Reels", "Facebook Reels", "YouTube Shorts"])
    duration = st.selectbox("Video length", ["30 seconds", "45 seconds", "60 seconds", "90 seconds"])
    style = st.selectbox("Delivery style", ["Storytelling", "Bold opinion", "Educational", "Entertaining", "Personal experience"])

tabs = st.tabs(["📊 Discover trends", "🎬 Production studio", "➕ Add a trend", "🔔 Alerts", "⭐ Saved ideas", "📥 Export"])

with tabs[0]:
    st.subheader("Trend discovery")
    regions = st.multiselect("Markets to scan", list(FEEDS), default=["Nigeria", "United States", "United Kingdom"])
    if st.button("🔄 Fetch latest trends", type="primary"):
        collected, errors = [], []
        bar = st.progress(0)
        for i, region in enumerate(regions):
            try: collected.extend(fetch_feed(region, FEEDS[region]))
            except Exception as exc: errors.append(f"{region}: {exc}")
            bar.progress((i + 1) / max(1, len(regions)))
        st.session_state.live_rows = collected
        st.session_state.feed_errors = errors
        st.session_state.last_fetch = datetime.now().strftime("%Y-%m-%d %H:%M")
    if st.session_state.get("last_fetch"):
        st.caption(f"Last fetch: {st.session_state.last_fetch}")
    for error in st.session_state.get("feed_errors", []): st.warning(error)
    rows = st.session_state.live_rows + st.session_state.manual_rows
    if rows:
        df = pd.DataFrame(rows)
        df["score"] = df.apply(lambda r: score_topic(r["topic"], r["region"], r.get("traffic", ""), r["pillar"]), axis=1)
        df["lifecycle"] = "Awaiting repeat observations"
        df["forecast"] = "Not available yet"
        selected = st.selectbox("Filter by pillar", ["All"] + sorted(df.pillar.unique().tolist()))
        if selected != "All": df = df[df.pillar == selected]
        df = df.sort_values("score", ascending=False)
        a,b,c = st.columns(3)
        a.metric("Topics found", len(df)); b.metric("Markets", df.region.nunique()); c.metric("Average opportunity score", round(df.score.mean()))
        st.dataframe(df[["topic","region","pillar","traffic","score","lifecycle","forecast","source"]], use_container_width=True, hide_index=True)
        st.session_state.current_trends = df.to_dict("records")
        st.caption("Lifecycle/forecast fields remain unavailable until the app has repeated dated observations. A single RSS snapshot cannot establish acceleration or predict a 7/30-day direction.")
    else:
        st.write("Fetch trends or add a topic manually to begin.")

with tabs[1]:
    st.subheader("🎬 AI Content Production Studio")
    st.write("Generate a ready-to-record speaking script, shot list, editing plan, caption and engagement prompt.")
    available = [r["topic"] for r in st.session_state.get("current_trends", [])]
    selected_topic = st.selectbox("Choose a discovered topic", ["Enter my own topic"] + available)
    topic = st.text_input("Topic to create content about") if selected_topic == "Enter my own topic" else selected_topic
    pillar = st.selectbox("Content pillar", PILLARS)
    extra_context = st.text_area("Add a verified fact, example or your personal angle (strongly recommended)", placeholder="Add a real example, your experience, or a source you checked.")
    if st.button("✨ Build my complete production package", type="primary"):
        if topic.strip():
            pack = make_content_pack(topic, pillar, audience, style, duration, platform)
            if extra_context.strip():
                pack["script"] += "\n\nCREATOR'S VERIFIED EXAMPLE\nWork this into the explanation: " + extra_context.strip()
            st.session_state.generated_pack = {"topic": topic, "pillar": pillar, **pack}
        else: st.warning("Enter a topic first.")
    if "generated_pack" in st.session_state:
        p = st.session_state.generated_pack
        st.markdown(f"### {p['topic']}")
        st.markdown("**1. Scroll-stopping opening**"); st.success(p["hook"])
        st.markdown("**2. Your exact speaking script**")
        st.text_area("Edit your script", p["script"], height=360, key="script_edit")
        st.markdown("**3. Camera and scene direction**"); st.text_area("Shot list", p["shots"], height=230, key="shots_edit")
        st.markdown("**4. Editing checklist**"); st.write(p["editing"])
        st.markdown("**5. Content angle**"); st.write(p["angle"])
        st.markdown("**6. Caption and hashtags**")
        st.text_area("Caption", p["caption"], key="caption_edit")
        st.code(p["hashtags"])
        st.markdown("**7. Engagement prompt**")
        st.info("End by asking one specific question viewers can answer from their own experience. Reply to early comments to continue the conversation.")
        if st.button("⭐ Save complete production package"):
            st.session_state.saved_ideas.append({
                "topic": p["topic"], "pillar": p["pillar"], "hook": p["hook"],
                "script": st.session_state.get("script_edit", p["script"]),
                "shots": st.session_state.get("shots_edit", p["shots"]),
                "caption": st.session_state.get("caption_edit", p["caption"]),
                "hashtags": p["hashtags"], "created_at": datetime.now().isoformat(timespec="minutes")
            })
            st.success("Production package saved for this session. Export it to keep a copy.")

with tabs[2]:
    st.subheader("Add a trend you spotted yourself")
    with st.form("manual"):
        t = st.text_input("Trend/topic")
        region = st.selectbox("Market", ["Nigeria","Africa","Worldwide","United States","United Kingdom","India"])
        pil = st.selectbox("Pillar", PILLARS + ["General / explore"])
        src = st.selectbox("Source", ["TikTok","X","Instagram","Facebook","Google Trends","Other"])
        evidence = st.text_input("What evidence did you observe?")
        ok = st.form_submit_button("Add trend")
        if ok and t.strip():
            st.session_state.manual_rows.append({"topic":t.strip(),"region":region,"pillar":pil,"source":src,"traffic":evidence or "Manually observed","link":"","collected_at":datetime.now(timezone.utc).isoformat(timespec="minutes")})
            st.success("Added. Return to Discover trends.")
        elif ok: st.error("Enter a topic.")

with tabs[3]:
    st.subheader("Notifications")
    st.write("Telegram alerts can send a trend digest when you press the button. Scheduled automatic alerts need an external scheduler and will be a later upgrade.")
    st.markdown("**Set up Telegram credentials in Streamlit Secrets**")
    st.code('TELEGRAM_BOT_TOKEN = "your_bot_token"\nTELEGRAM_CHAT_ID = "your_chat_id"')
    if st.button("📨 Send me a test Telegram message"):
        try:
            success, msg = send_telegram("TrendRadar AI is connected. Your alert channel is ready.")
            if success: st.success(msg)
            else: st.warning(msg)
        except Exception as exc: st.error(f"Telegram error: {exc}")
    if st.button("Send current top trends to Telegram"):
        rows = st.session_state.get("current_trends", [])
        if not rows: st.warning("Fetch trends first.")
        else:
            digest = "📡 TrendRadar AI — current opportunities\n\n" + "\n".join(
                f"• {r['topic']} | {r['region']} | Score {r.get('score','-')}" for r in rows[:10]
            )
            try:
                success, msg = send_telegram(digest)
                st.success(msg) if success else st.warning(msg)
            except Exception as exc: st.error(f"Telegram error: {exc}")
    st.caption("Never paste bot tokens into GitHub or ordinary chat. Store them only in Streamlit Secrets.")

with tabs[4]:
    st.subheader("Saved production packages")
    if st.session_state.saved_ideas:
        st.dataframe(pd.DataFrame(st.session_state.saved_ideas), use_container_width=True, hide_index=True)
    else: st.write("No saved packages yet.")

with tabs[5]:
    st.subheader("Export")
    rows = st.session_state.get("current_trends", [])
    if rows:
        st.download_button("⬇️ Download trends CSV", pd.DataFrame(rows).to_csv(index=False).encode("utf-8"), "trendradar_trends.csv", "text/csv")
    if st.session_state.saved_ideas:
        st.download_button("⬇️ Download production packages CSV", pd.DataFrame(st.session_state.saved_ideas).to_csv(index=False).encode("utf-8"), "trendradar_production_packages.csv", "text/csv")
    st.caption("This version keeps working data in the app session. Export important work before closing."https://github.com/favorsomtochukwu2-rgb/trendradar-ai)
