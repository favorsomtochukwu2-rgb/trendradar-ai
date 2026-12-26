import os
import requests
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

FEEDS = {
    "Nigeria": "https://trends.google.com/trending/rss?geo=NG",
    "United States": "https://trends.google.com/trending/rss?geo=US",
    "United Kingdom": "https://trends.google.com/trending/rss?geo=GB",
    "India": "https://trends.google.com/trending/rss?geo=IN",
}
PILLARS = {
    "Graphic design": ["design", "canva", "photoshop", "logo", "poster", "branding", "font"],
    "AI and automation": ["ai", "artificial intelligence", "chatgpt", "automation", "robot", "gemini", "claude", "openai"],
    "Content creation": ["tiktok", "instagram", "youtube", "creator", "video", "reels", "editing", "viral", "content"],
    "Digital skills and education": ["student", "school", "education", "course", "learn", "skill", "exam", "teacher", "tech"],
    "Personal branding and growth": ["business", "entrepreneur", "career", "motivation", "success", "personal brand", "money", "productivity"],
}

def classify(topic):
    t = topic.lower()
    for pillar, words in PILLARS.items():
        if any(word in t for word in words):
            return pillar
    return "General / explore"

def fetch(region, url):
    response = requests.get(
        url,
        headers={"User-Agent": "TrendRadarAI/1.2 (+daily digest)"},
        timeout=25,
    )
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
                "topic": title,
                "region": region,
                "pillar": classify(title),
                "traffic": traffic or "Not supplied",
                "link": link,
            })
    return rows

def score(row):
    value = 35
    digits = "".join(ch for ch in row["traffic"] if ch.isdigit())
    if digits:
        value += min(25, int(digits) / 10000)
    if row["region"] == "Nigeria":
        value += 12
    if row["pillar"] != "General / explore":
        value += 18
    if len(row["topic"].split()) <= 5:
        value += 5
    return min(95, int(value))

def send_telegram(message):
    token = os.environ["TELEGRAM_BOT_TOKEN"]
    chat_id = os.environ["TELEGRAM_CHAT_ID"]
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    response = requests.post(
        url,
        data={"chat_id": chat_id, "text": message, "disable_web_page_preview": True},
        timeout=25,
    )
    response.raise_for_status()
    result = response.json()
    if not result.get("ok"):
        raise RuntimeError(f"Telegram API returned an error: {result}")

def main():
    all_rows, errors = [], []
    for region, url in FEEDS.items():
        try:
            all_rows.extend(fetch(region, url))
        except Exception as exc:
            errors.append(f"{region}: {type(exc).__name__}")

    for row in all_rows:
        row["score"] = score(row)
    all_rows.sort(key=lambda row: row["score"], reverse=True)

    now = datetime.now(timezone.utc).strftime("%d %b %Y, %H:%M UTC")
    lines = [
        "📡 TRE NDRADAR AI | DAILY TREND BRIEF".replace("TRE NDRADAR", "TREND RADAR"),
        f"Generated: {now}",
        "",
        "Signal source: Google Trends search interest (not direct TikTok, Instagram, Facebook or X engagement).",
        "Scores are heuristic opportunity rankings, not probabilities of virality.",
        "",
        "🔥 TOP TREND SIGNALS",
    ]
    if all_rows:
        for index, row in enumerate(all_rows[:10], 1):
            lines.append(
                f"{index}. {row['topic']} | {row['region']} | {row['pillar']} | Score {row['score']}"
            )
            if row["link"]:
                lines.append(row["link"])
    else:
        lines.append("No trend items were retrieved today. Check feed availability and workflow logs.")

    lines += ["", "💡 CONTENT OPPORTUNITIES"]
    matched = [row for row in all_rows if row["pillar"] != "General / explore"]
    chosen, seen = [], set()
    for row in matched:
        if row["pillar"] not in seen:
            chosen.append(row)
            seen.add(row["pillar"])
        if len(chosen) == 3:
            break
    if chosen:
        for row in chosen:
            lines.append(f"• {row['pillar']}: Create an explainer about “{row['topic']}”.")
            lines.append("  Suggested opening: “Most people are noticing this trend. Here's what it could mean in practical terms.”")
            lines.append("  Before publishing, verify the facts and add a real example or demonstration.")
    else:
        lines.append("No pillar-matched topics were found today. Review the dashboard and add manually observed topics.")

    if errors:
        lines += ["", "⚠️ FEED STATUS", *[f"• {error}" for error in errors]]

    message = "\n".join(lines)
    # Telegram sendMessage has a 4096-character limit.
    send_telegram(message[:3900])

if __name__ == "__main__":
    main()
