import streamlit as st
import pandas as pd
import requests
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
import re

st.set_page_config(page_title="TrendRadar AI", page_icon="📡", layout="wide", initial_sidebar_state="expanded")

# ───────────────────────── DESIGN SYSTEM ─────────────────────────
BG = "#070B14"
PANEL = "#101827"
PANEL_2 = "#0D1421"
LINE = "#202C40"
TEXT = "#EAF1FF"
MUTED = "#91A0B8"
BLUE = "#4F8CFF"
CYAN = "#38D9F5"
PURPLE = "#A78BFA"
GREEN = "#32D6A0"
AMBER = "#F6BD60"

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');
:root {{ color-scheme: dark; }}
html, body, [class*="css"] {{ font-family: 'DM Sans', sans-serif; }}
.stApp {{ background: radial-gradient(ellipse at 12% -5%, rgba(47,95,185,.20), transparent 34%), radial-gradient(ellipse at 90% 0%, rgba(111,72,184,.13), transparent 28%), {BG}; color: {TEXT}; }}
[data-testid="stHeader"] {{ background: rgba(7,11,20,.82); }}
[data-testid="stSidebar"] {{ background: linear-gradient(180deg,#0D1524 0%,#090F1B 100%); border-right:1px solid {LINE}; }}
[data-testid="stSidebar"] * {{ color:{TEXT}; }}
.block-container {{ max-width: 1440px; padding-top: 2rem; padding-bottom: 3rem; }}
h1,h2,h3,h4 {{ font-family:'Space Grotesk',sans-serif !important; color:{TEXT} !important; letter-spacing:-.035em; }}
h1 {{ font-size:2.15rem !important; }}
h2 {{ font-size:1.45rem !important; }}
p, label, .stMarkdown {{ color:{TEXT}; }}
small, .muted {{ color:{MUTED} !important; }}
[data-testid="stMetric"] {{ background:linear-gradient(145deg,#121E31,#0C1422); border:1px solid {LINE}; border-radius:16px; padding:18px 18px 14px; box-shadow:0 10px 28px rgba(0,0,0,.16); }}
[data-testid="stMetricLabel"] {{ color:{MUTED} !important; font-size:.82rem; }}
[data-testid="stMetricValue"] {{ color:{TEXT} !important; font-family:'Space Grotesk',sans-serif; }}
.stButton>button, .stDownloadButton>button {{ border-radius:11px; border:1px solid #315CA5; background:linear-gradient(135deg,#2563EB,#4F8CFF); color:white; font-weight:700; min-height:2.7rem; box-shadow:0 8px 24px rgba(37,99,235,.17); }}
.stButton>button:hover, .stDownloadButton>button:hover {{ border-color:{CYAN}; color:white; transform:translateY(-1px); }}
button[kind="secondary"] {{ background:#121D2E !important; border:1px solid {LINE} !important; }}
.stTextInput input,.stTextArea textarea,.stSelectbox div[data-baseweb="select"],.stMultiSelect div[data-baseweb="select"] {{ background:#0C1524 !important; border-color:#26354C !important; color:{TEXT} !important; border-radius:10px !important; }}
.stTabs [data-baseweb="tab-list"] {{ gap:7px; background:#0B1320; padding:7px; border:1px solid {LINE}; border-radius:13px; }}
.stTabs [data-baseweb="tab"] {{ border-radius:9px; color:{MUTED}; padding:9px 14px; }}
.stTabs [aria-selected="true"] {{ background:#1A2E4D !important; color:white !important; }}
.stProgress>div>div {{ background:linear-gradient(90deg,{BLUE},{CYAN}); }}
[data-testid="stDataFrame"] {{ border:1px solid {LINE}; border-radius:13px; overflow:hidden; }}
hr {{ border-color:{LINE}; }}
.hero {{ background:linear-gradient(120deg,rgba(24,52,91,.92),rgba(25,27,58,.94) 65%,rgba(46,31,76,.9)); border:1px solid #2C4773; padding:26px 28px; border-radius:20px; box-shadow:0 18px 48px rgba(0,0,0,.22); margin-bottom:18px; position:relative; overflow:hidden; }}
.hero:after {{ content:' '; position:absolute; width:230px; height:230px; right:-70px; top:-130px; border-radius:50%; border:1px solid rgba(90,160,255,.22); box-shadow:0 0 0 24px rgba(90,160,255,.035),0 0 0 50px rgba(90,160,255,.025); }}
.eyebrow {{ text-transform:uppercase; letter-spacing:.16em; color:#8FB9FF; font-size:.70rem; font-weight:700; margin-bottom:8px; }}
.hero-title {{ font-family:'Space Grotesk',sans-serif; font-size:2rem; line-height:1.12; font-weight:700; color:white; margin:0 0 9px; }}
.hero-sub {{ color:#C0D0EA; font-size:.97rem; max-width:720px; }}
.section-kicker {{ color:#8FB9FF; text-transform:uppercase; letter-spacing:.14em; font-size:.68rem; font-weight:700; margin-bottom:5px; }}
.trend-card {{ background:linear-gradient(145deg,#121D2D,#0D1522); border:1px solid {LINE}; border-radius:15px; padding:17px; margin:8px 0; min-height:178px; }}
.trend-title {{ font-family:'Space Grotesk',sans-serif; color:{TEXT}; font-size:1.05rem; font-weight:700; line-height:1.35; margin:7px 0 12px; }}
.pill {{ display:inline-block; padding:4px 9px; border-radius:999px; background:#172B49; border:1px solid #294D7B; color:#9FC3FF; font-size:.68rem; font-weight:700; margin:2px 5px 2px 0; }}
.score {{ font-family:'Space Grotesk',sans-serif; font-size:1.65rem; color:#8CB7FF; font-weight:700; }}
.score-label {{ color:{MUTED}; font-size:.68rem; text-transform:uppercase; letter-spacing:.1em; }}
.info-strip {{ padding:12px 15px; border-radius:12px; background:#101E31; border:1px solid #233C5C; color:#BED4F5; font-size:.84rem; }}
.subtle {{ color:{MUTED}; font-size:.83rem; }}
.stAlert {{ border-radius:12px; }}
@media(max-width:700px) {{ .block-container {{padding:1rem .8rem 2rem;}} .hero {{padding:21px 18px;}} .hero-title {{font-size:1.65rem;}} h1 {{font-size:1.75rem !important;}} .stTabs [data-baseweb="tab"] {{padding:8px 9px; font-size:.77rem;}} }}
</style>
""", unsafe_allow_html=True)

PILLARS = ["Graphic design", "AI and automation", "Content creation", "Digital skills and education", "Personal branding and growth"]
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
            if child.tag.split("}")[-1] == "approx_traffic": traffic = (child.text or "").strip()
        if title:
            rows.append({"topic":title,"region":region,"source":"Google Trends RSS","traffic":traffic or "Not supplied","link":link,"pillar":classify_topic(title),"collected_at":datetime.now(timezone.utc).isoformat(timespec="minutes")})
    return rows

def score_topic(topic, region, traffic, pillar):
    score = 35
    digits = re.sub(r"[^0-9]", "", str(traffic))
    if digits:
        try: score += min(25, int(digits) / 10000)
        except ValueError: pass
    if region == "Nigeria": score += 12
    if pillar != "General / explore": score += 18
    if len(topic.split()) <= 5: score += 5
    return int(min(95, score))

def make_content_pack(topic, pillar, audience, style, duration, platform):
    angles = {
        "Graphic design": ("Your design may be losing attention for one reason you haven't noticed.", "Show a weak design choice, explain why it hurts clarity, then demonstrate a better option."),
        "AI and automation": ("People are talking about this AI topic, but here's the part that matters in everyday life.", "Show one practical task, demonstrate the workflow, and explain what still needs human judgement."),
        "Content creation": ("Stop scrolling for a second. This creator lesson could change how you make your next video.", "Show the common creator mistake, demonstrate a stronger approach, then give viewers a repeatable tip."),
        "Digital skills and education": ("A lot of people want better opportunities, but they may be overlooking this skill.", "Connect the topic to a real learning or work situation, teach one actionable step, and give a small exercise."),
        "Personal branding and growth": ("Let me challenge one belief that keeps people from making progress.", "State the belief, explain its hidden cost, offer a practical alternative, and give viewers one action to try.")
    }
    hook, direction = angles.get(pillar, ("There is more to this trending topic than the headline. Let's unpack what actually matters.", "Give the audience context, a useful explanation, and one practical takeaway."))
    hook = hook.replace("this AI topic", topic).replace("this trending topic", topic)
    seconds = int(duration.split()[0])
    beats = [
        ("0–3 seconds | Pattern interrupt", hook + " Don't introduce yourself first. Start directly with this line."),
        ("3–10 seconds | Make the problem real", f"Say: “Here's why {topic} matters to {audience}. If you've ever wondered how this affects your work, learning or everyday decisions, stay with me.”"),
        ("10–25 seconds | Explain in plain language", f"Say: “In simple terms, {topic} is something people are paying attention to. The important thing is to separate what we know from what people are merely claiming. Here's the key point: [insert a verified fact or example about {topic}].”"),
        ("25–40 seconds | Deliver practical value", "Say: “So what can you actually do with this? First, [practical step one]. Second, [practical step two]. And third, [one mistake to avoid].”"),
        ("40–50 seconds | Make it memorable", f"Say: “The lesson is not just to follow {topic}. It's to understand it well enough to make a smarter decision or create something useful from it.”"),
        ("Final seconds | Invite participation", "Say: “What's your take? Would you try this, or do you see it differently? Tell me in the comments. I'll respond to the most interesting answers.”")
    ]
    if seconds < 40: beats = [beats[0], beats[1], beats[3], beats[5]]
    script = "\n\n".join(f"{heading}\n{line}" for heading,line in beats)
    shots = ["Shot 1: Vertical 9:16, camera at eye level, medium close-up. Look directly into the lens. Begin speaking immediately.","Shot 2: Move slightly closer or change angle when introducing the problem. Add a large 3–6 word text overlay.","Shot 3: Cut to a screen recording, example, demonstration or relevant B-roll while explaining the verified fact.","Shot 4: Return to your face for the practical steps. Use fingers to count each point.","Shot 5: Hold eye contact for the takeaway and final question. Leave a short pause after the question."]
    edit = ["Remove dead air and long pauses, but keep natural delivery.","Use readable burned-in subtitles. Highlight only key words, not every sentence.","Change the visual every 2–4 seconds where it supports the explanation.","Use a subtle background beat below the voice. Voice must remain clear.","Show the hook as on-screen text in the first second; finish with the audience question."]
    caption = f"{topic}: here's the part worth understanding. I break it down into practical points for {audience}. What do you think? Share your perspective below."
    return {"hook":hook,"script":script,"shots":"\n\n".join(shots),"editing":"\n".join(f"• {x}" for x in edit),"angle":direction,"caption":caption,"hashtags":"#TrendRadar #LearnSomethingNew #DigitalSkills #ContentCreator","platform":platform,"duration":duration}

def send_telegram(message):
    token = st.secrets.get("TELEGRAM_BOT_TOKEN", "")
    chat_id = st.secrets.get("TELEGRAM_CHAT_ID", "")
    if not token or not chat_id: return False, "Add TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID in Streamlit Secrets first."
    response = requests.post(f"https://api.telegram.org/bot{token}/sendMessage",data={"chat_id":chat_id,"text":message},timeout=20)
    response.raise_for_status()
    return True, "Telegram message sent."

def metric_card(label, value, note=""):
    st.markdown(f'<div class="trend-card" style="min-height:100px;padding:14px 16px"><div class="score-label">{label}</div><div class="score">{value}</div><div class="subtle">{note}</div></div>', unsafe_allow_html=True)

# Persistent-in-session state, matching the original app behavior.
for key, default in [("manual_rows",[]),("saved_ideas",[]),("live_rows",[])]:
    if key not in st.session_state: st.session_state[key] = default

with st.sidebar:
    st.markdown(f'<div style="padding:8px 0 18px"><div style="font-family:Space Grotesk;font-size:1.28rem;font-weight:700;color:white">📡 TrendRadar<span style="color:{CYAN}"> AI</span></div><div class="subtle">CREATOR INTELLIGENCE</div></div>', unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("**YOUR CREATOR PROFILE**")
    focus = st.multiselect("Content pillars", PILLARS, default=PILLARS)
    audience = st.selectbox("Primary audience", ["Nigerian young people","Students","Creators","Small businesses","Entrepreneurs","General audience"])
    platform = st.selectbox("Target platform", ["TikTok","Instagram Reels","Facebook Reels","YouTube Shorts"])
    duration = st.selectbox("Video length", ["30 seconds","45 seconds","60 seconds","90 seconds"])
    style = st.selectbox("Delivery style", ["Storytelling","Bold opinion","Educational","Entertaining","Personal experience"])
    st.markdown("---")
    st.markdown('<div class="subtle">WORKSPACE STATUS</div>', unsafe_allow_html=True)
    st.markdown(f'<span class="pill">● Local session</span><span class="pill">Creator mode</span>', unsafe_allow_html=True)
    st.caption("Export important work before closing the app. Session data may reset.")

st.markdown(f"""
<div class="hero">
  <div class="eyebrow">INTELLIGENCE FOR THE NEXT WAVE</div>
  <div class="hero-title">See the signal.<br>Shape the conversation.</div>
  <div class="hero-sub">Discover emerging topics, understand the opportunity and turn useful signals into content worth watching.</div>
</div>
""", unsafe_allow_html=True)

# Source integrity notice remains explicit and highly visible.
st.markdown('<div class="info-strip">ⓘ <b>Data transparency:</b> Google Trends reflects search interest, not TikTok or Instagram video views, likes, comments or shares. Manually added platform observations are labelled separately. Scores are heuristic opportunity rankings, not virality probabilities.</div>', unsafe_allow_html=True)
st.write("")

tabs = st.tabs(["◈  Overview & trends", "✦  Production studio", "＋  Add observation", "◉  Alerts", "☆  Saved ideas", "↓  Export"])

with tabs[0]:
    st.markdown('<div class="section-kicker">LIVE INTELLIGENCE</div>', unsafe_allow_html=True)
    st.subheader("Trend discovery")
    top_left, top_right = st.columns([3,1])
    with top_left:
        regions = st.multiselect("Markets to scan", list(FEEDS), default=["Nigeria","United States","United Kingdom"], label_visibility="collapsed")
    with top_right:
        fetch = st.button("↻  Fetch latest trends", type="primary", use_container_width=True)
    if fetch:
        collected, errors = [], []
        bar = st.progress(0)
        for i, region in enumerate(regions):
            try: collected.extend(fetch_feed(region, FEEDS[region]))
            except Exception as exc: errors.append(f"{region}: {exc}")
            bar.progress((i+1)/max(1,len(regions)))
        st.session_state.live_rows = collected
        st.session_state.feed_errors = errors
        st.session_state.last_fetch = datetime.now().strftime("%Y-%m-%d %H:%M")
        st.rerun()
    if st.session_state.get("last_fetch"):
        st.caption(f"Last refresh · {st.session_state.last_fetch}")
    for error in st.session_state.get("feed_errors",[]): st.warning(error)
    rows = st.session_state.live_rows + st.session_state.manual_rows
    if rows:
        df = pd.DataFrame(rows)
        df["score"] = df.apply(lambda r: score_topic(r["topic"],r["region"],r.get("traffic",""),r["pillar"]),axis=1)
        df["lifecycle"] = "Awaiting repeat observations"
        df["forecast"] = "Not available yet"
        f1,f2 = st.columns([2,1])
        with f1: selected = st.selectbox("Filter by content pillar",["All"] + sorted(df.pillar.unique().tolist()))
        with f2: st.caption("Sorted by opportunity score")
        if selected != "All": df = df[df.pillar == selected]
        df = df.sort_values("score",ascending=False)
        a,b,c = st.columns(3)
        a.metric("Topics in view",len(df)); b.metric("Markets represented",df.region.nunique()); c.metric("Avg. opportunity score",round(df.score.mean()) if len(df) else "—")
        st.markdown("#### Emerging signals")
        # Cards are rendered in responsive Streamlit columns; each source remains explicit.
        for start in range(0,len(df),2):
            cols = st.columns(2)
            for col, (_,r) in zip(cols,df.iloc[start:start+2].iterrows()):
                with col:
                    st.markdown(f'''<div class="trend-card"><div><span class="pill">{r['region']}</span><span class="pill">{r['source']}</span></div><div class="trend-title">{r['topic']}</div><div class="subtle">{r['pillar']} · {r.get('traffic','No traffic data')}</div><div style="display:flex;justify-content:space-between;align-items:end;margin-top:14px"><div><div class="score-label">Opportunity score</div><div class="score">{r['score']}<span style="font-size:.8rem;color:{MUTED}">/100</span></div></div><div style="text-align:right"><div class="score-label">Trend outlook</div><div style="color:{AMBER};font-size:.8rem">Not established</div></div></div></div>''',unsafe_allow_html=True)
                    if r.get("link"):
                        st.link_button("Open source ↗",r["link"],use_container_width=True)
        st.session_state.current_trends = df.to_dict("records")
        st.caption("Lifecycle and 7/30-day forecasts require repeated dated observations. A single RSS snapshot cannot establish acceleration or predict direction.")
    else:
        st.markdown('<div class="trend-card"><div class="eyebrow">YOUR RADAR IS READY</div><div class="trend-title">No signals loaded yet</div><div class="subtle">Choose your markets and fetch the latest search-interest signals, or add a platform observation manually.</div></div>',unsafe_allow_html=True)

with tabs[1]:
    st.markdown('<div class="section-kicker">FROM SIGNAL TO STORY</div>',unsafe_allow_html=True)
    st.subheader("AI Content Production Studio")
    st.write("Build a ready-to-record package with a hook, timed script, camera directions, edit plan and caption.")
    available = [r["topic"] for r in st.session_state.get("current_trends",[])]
    c1,c2 = st.columns([2,1])
    with c1: selected_topic = st.selectbox("Start with a discovered topic",["Enter my own topic"]+available)
    with c2: pillar = st.selectbox("Content pillar",PILLARS)
    topic = st.text_input("Your topic") if selected_topic == "Enter my own topic" else selected_topic
    extra_context = st.text_area("Add a verified fact, example or your personal angle",placeholder="A real example, your own experience, or a source you checked...")
    if st.button("✦  Build my production package",type="primary"):
        if topic.strip():
            pack = make_content_pack(topic,pillar,audience,style,duration,platform)
            if extra_context.strip(): pack["script"] += "\n\nCREATOR'S VERIFIED EXAMPLE\nWork this into the explanation: "+extra_context.strip()
            st.session_state.generated_pack = {"topic":topic,"pillar":pillar,**pack}
        else: st.warning("Enter a topic first.")
    if "generated_pack" in st.session_state:
        p = st.session_state.generated_pack
        st.markdown(f'<div class="trend-card"><div class="eyebrow">YOUR CONTENT BLUEPRINT</div><div class="trend-title">{p["topic"]}</div><span class="pill">{p["platform"]}</span><span class="pill">{p["duration"]}</span><span class="pill">{p["pillar"]}</span></div>',unsafe_allow_html=True)
        left,right = st.columns([1,1])
        with left:
            st.markdown("#### 01 · Opening hook")
            st.info(p["hook"])
            st.markdown("#### 02 · Speaking script")
            script = st.text_area("Edit your script",p["script"],height=340,key="script_edit")
            st.markdown("#### 03 · Filming plan")
            shots = st.text_area("Scene-by-scene shot list",p["shots"],height=250,key="shots_edit")
        with right:
            st.markdown("#### 04 · Editing checklist")
            st.markdown(p["editing"])
            st.markdown("#### 05 · Content angle")
            st.write(p["angle"])
            st.markdown("#### 06 · Caption and hashtags")
            caption = st.text_area("Caption",p["caption"],height=150,key="caption_edit")
            st.code(p["hashtags"])
            st.markdown("#### 07 · Engagement prompt")
            st.success("End with one specific question viewers can answer from their own experience. Reply to early comments to continue the conversation.")
        if st.button("☆  Save complete production package"):
            st.session_state.saved_ideas.append({"topic":p["topic"],"pillar":p["pillar"],"hook":p["hook"],"script":script,"shots":shots,"caption":caption,"hashtags":p["hashtags"],"created_at":datetime.now().isoformat(timespec="minutes")})
            st.success("Saved for this session. Export it to keep a copy.")

with tabs[2]:
    st.markdown('<div class="section-kicker">FIELD NOTES</div>',unsafe_allow_html=True)
    st.subheader("Add a trend observation")
    st.caption("Log a topic you found on a platform. Only enter metrics you actually observed.")
    with st.form("manual"):
        t = st.text_input("Trend or topic")
        region = st.selectbox("Market",["Nigeria","Africa","Worldwide","United States","United Kingdom","India"])
        pil = st.selectbox("Content pillar",PILLARS+["General / explore"])
        src = st.selectbox("Observed on",["TikTok","Instagram","X","Facebook","Google Trends","Other"])
        evidence = st.text_input("Engagement evidence or notes",placeholder="e.g. 120K views, 8K likes, 430 comments")
        source_link = st.text_input("Post or source link (optional)")
        ok = st.form_submit_button("＋  Save observation")
        if ok and t.strip():
            st.session_state.manual_rows.append({"topic":t.strip(),"region":region,"pillar":pil,"source":src,"traffic":evidence or "Manually observed","link":source_link.strip(),"collected_at":datetime.now(timezone.utc).isoformat(timespec="minutes")})
            st.success("Observation added. Find it in Overview & trends.")
        elif ok: st.error("Enter a topic first.")

with tabs[3]:
    st.markdown('<div class="section-kicker">STAY IN THE LOOP</div>',unsafe_allow_html=True)
    st.subheader("Telegram notifications")
    st.markdown('<div class="info-strip">Your existing Telegram bot connection is retained. Use the test button or send the current top-trend digest.</div>',unsafe_allow_html=True)
    with st.expander("Credential setup reference"):
        st.code('TELEGRAM_BOT_TOKEN = "your_bot_token"\nTELEGRAM_CHAT_ID = "your_chat_id"')
        st.caption("Keep credentials only in Streamlit Secrets. Never commit bot tokens to GitHub or paste them into chat.")
    col1,col2 = st.columns(2)
    with col1:
        if st.button("↗  Send test message",use_container_width=True):
            try:
                success,msg=send_telegram("TrendRadar AI is connected. Your alert channel is ready.")
                st.success(msg) if success else st.warning(msg)
            except Exception as exc: st.error(f"Telegram error: {exc}")
    with col2:
        if st.button("⇧  Send top trends",use_container_width=True):
            rows=st.session_state.get("current_trends",[])
            if not rows: st.warning("Fetch trends first.")
            else:
                digest="📡 TrendRadar AI — current opportunities\n\n"+"\n".join(f"• {r['topic']} | {r['region']} | Score {r.get('score','-')}" for r in rows[:10])
                try:
                    success,msg=send_telegram(digest)
                    st.success(msg) if success else st.warning(msg)
                except Exception as exc: st.error(f"Telegram error: {exc}")
    st.markdown("#### Daily delivery")
    st.markdown('<div class="trend-card"><div class="trend-title">Your scheduled Telegram report</div><div class="subtle">The existing GitHub Actions daily report remains separate from this app. Its schedule and repository secrets are not changed by this visual redesign.</div></div>',unsafe_allow_html=True)

with tabs[4]:
    st.markdown('<div class="section-kicker">YOUR CREATOR LIBRARY</div>',unsafe_allow_html=True)
    st.subheader("Saved production packages")
    if st.session_state.saved_ideas:
        for i,item in enumerate(st.session_state.saved_ideas):
            with st.expander(f"☆  {item['topic']} · {item['created_at']}"):
                st.markdown(f"**{item['pillar']}**")
                st.markdown("**Hook**")
                st.write(item["hook"])
                st.markdown("**Script**")
                st.text(item["script"])
                st.markdown("**Filming plan**")
                st.text(item["shots"])
                st.markdown("**Caption**")
                st.write(item["caption"])
                st.code(item["hashtags"])
    else:
        st.markdown('<div class="trend-card"><div class="trend-title">Your library is waiting</div><div class="subtle">Save a production package from the studio and it will appear here.</div></div>',unsafe_allow_html=True)

with tabs[5]:
    st.markdown('<div class="section-kicker">TAKE YOUR WORK WITH YOU</div>',unsafe_allow_html=True)
    st.subheader("Export your data")
    rows=st.session_state.get("current_trends",[])
    ideas=st.session_state.saved_ideas
    x1,x2=st.columns(2)
    with x1:
        metric_card("TREND RECORDS",len(rows),"Current filtered view")
        if rows: st.download_button("↓  Download trends CSV",pd.DataFrame(rows).to_csv(index=False).encode("utf-8"),"trendradar_trends.csv","text/csv",use_container_width=True)
    with x2:
        metric_card("SAVED PACKAGES",len(ideas),"Production ideas in this session")
        if ideas: st.download_button("↓  Download production packages",pd.DataFrame(ideas).to_csv(index=False).encode("utf-8"),"trendradar_production_packages.csv","text/csv",use_container_width=True)
    st.caption("Working data is held in the app session, as in the current version. Export important work before closing.")

st.markdown("---")
st.markdown('<div style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px"><span class="subtle">📡 TREND RADAR AI · CREATOR INTELLIGENCE</span><span class="subtle">Signal responsibly. Create intentionally.</span></div>',unsafe_allow_html=True)
