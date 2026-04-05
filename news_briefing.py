"""
News Briefing Agent v1.0
AI-powered daily news briefings on any topic.
Sells on ACP marketplace.
"""
import os, sys, json, time
from pathlib import Path
from datetime import datetime
from loguru import logger
import requests
import feedparser

# ─── Config ─────────────────────────────────────────────────────────────────
VERSION = "1.0"
CACHE_DIR = Path("/tmp/news_briefing_cache")
CACHE_DIR.mkdir(exist_ok=True)

# MiniMax API (for summarization)
MINIMAX_API_KEY = os.getenv("MINIMAX_API_KEY", "")
MINIMAX_URL = "https://api.minimax.io/v1/text/chatcompletion_v2"
MINIMAX_MODEL = "MiniMax-M2.7"

# RSS Sources
RSS_FEEDS = {
    "world": "https://feeds.bbci.co.uk/news/world/rss.xml",
    "business": "https://feeds.bbci.co.uk/news/business/rss.xml",
    "tech": "https://feeds.bbci.co.uk/news/technology/rss.xml",
    "science": "https://feeds.bbci.co.uk/news/science_and_environment/rss.xml",
    "reuters": "https://www.reutersagency.com/feed/?best-regions=world&post_type=best",
    "npr": "https://feeds.npr.org/1001/rss.xml",
    "aljazeera": "https://www.aljazeera.com/xml/rss/all.xml",
}

# ─── Logging ─────────────────────────────────────────────────────────────────
logger.add(
    CACHE_DIR / "news_briefing.log",
    rotation="10 MB",
    retention="7 days",
    level="INFO"
)

# ─── MiniMax LLM ─────────────────────────────────────────────────────────────
def llm_summarize(texts: list[str], topic: str = None) -> str:
    """Use MiniMax to summarize news into a briefing."""
    if not MINIMAX_API_KEY:
        return fallback_summarize(texts, topic)
    
    if not texts:
        return "No news available for this topic today."
    
    # Combine texts
    news_text = "\n\n".join([f"- {t}" for t in texts[:20]])  # Limit to 20 items
    
    topic_instruction = f"Focus on {topic} news." if topic else "General news briefing."
    
    prompt = f"""{topic_instruction}

Summarize these news headlines into a concise daily briefing format.
Group by category if relevant. Keep it informative but brief.

Headlines:
{news_text}

Format your response as:
# 📰 News Briefing - [DATE]

## Top Stories
[3-5 key stories with brief context]

## By Category
[Organized sections if applicable]

## Quick Hits
[Brief 1-2 sentence mentions of other notable stories]
"""
    
    try:
        resp = requests.post(
            MINIMAX_URL,
            headers={
                "Authorization": f"Bearer {MINIMAX_API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": MINIMAX_MODEL,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.3,
                "max_tokens": 1000
            },
            timeout=30
        )
        if resp.status_code == 200:
            data = resp.json()
            content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
            if content:
                return content
    except Exception as e:
        logger.error(f"MiniMax error: {e}")
    
    return fallback_summarize(texts, topic)

def fallback_summarize(texts: list[str], topic: str = None) -> str:
    """Fallback summarization without LLM."""
    if not texts:
        return "No news available for this topic today."
    
    date = datetime.now().strftime("%Y-%m-%d")
    result = f"# 📰 News Briefing - {date}\n\n"
    
    if topic:
        result += f"**Topic: {topic.upper()}**\n\n"
    
    result += "## Headlines\n\n"
    for i, text in enumerate(texts[:10], 1):
        result += f"{i}. {text}\n"
    
    return result

# ─── RSS Fetcher ─────────────────────────────────────────────────────────────
def fetch_rss(url: str) -> list:
    """Fetch and parse RSS feed."""
    try:
        resp = requests.get(url, timeout=10)
        if resp.status_code != 200:
            return []
        
        feed = feedparser.parse(resp.text)
        items = []
        for entry in feed.entries[:15]:  # Top 15 items
            title = entry.get("title", "")
            if title:
                items.append(title)
        return items
    except Exception as e:
        logger.error(f"RSS fetch error for {url}: {e}")
        return []

def get_news_items(topic: str = None) -> list[str]:
    """Get all news items, optionally filtered by topic."""
    all_items = []
    
    # Select feeds based on topic
    if topic and topic.lower() in ["tech", "technology"]:
        feeds_to_fetch = {"tech": RSS_FEEDS["tech"]}
    elif topic and topic.lower() in ["business", "finance", "money"]:
        feeds_to_fetch = {"business": RSS_FEEDS["business"]}
    elif topic and topic.lower() in ["science", "science"]:
        feeds_to_fetch = {"science": RSS_FEEDS["science"]}
    else:
        feeds_to_fetch = {
            "world": RSS_FEEDS["world"],
            "business": RSS_FEEDS["business"],
            "tech": RSS_FEEDS["tech"],
        }
    
    for name, url in feeds_to_fetch.items():
        items = fetch_rss(url)
        all_items.extend(items)
        time.sleep(0.5)  # Rate limit
    
    # Remove duplicates while preserving order
    seen = set()
    unique_items = []
    for item in all_items:
        if item not in seen:
            seen.add(item)
            unique_items.append(item)
    
    return unique_items

# ─── Briefing Generator ─────────────────────────────────────────────────────
def generate_briefing(topic: str = None, use_llm: bool = True) -> dict:
    """Generate a news briefing."""
    logger.info(f"📰 Generating news briefing (topic: {topic or 'all'})...")
    
    start = time.time()
    news_items = get_news_items(topic)
    elapsed = time.time() - start
    
    if not news_items:
        return {
            "success": False,
            "briefing": "No news available today. Please try again later.",
            "topic": topic,
            "items_count": 0,
            "elapsed": round(elapsed, 1)
        }
    
    # Generate summary
    if use_llm and MINIMAX_API_KEY:
        briefing = llm_summarize(news_items, topic)
    else:
        briefing = fallback_summarize(news_items, topic)
    
    result = {
        "success": True,
        "briefing": briefing,
        "topic": topic,
        "items_count": len(news_items),
        "elapsed": round(elapsed, 1),
        "generated_at": datetime.now().isoformat()
    }
    
    logger.info(f"✅ Briefing generated: {len(news_items)} items in {elapsed:.1f}s")
    return result

# ─── Topic-Specific Briefings ────────────────────────────────────────────────
BRIEFING_TOPICS = {
    "tech": "Technology & AI",
    "business": "Business & Finance",
    "crypto": "Cryptocurrency & Blockchain",
    "sports": "Sports News",
    "ai": "Artificial Intelligence",
    "world": "World News",
    "science": "Science & Environment",
}

def generate_topic_briefing(topic: str) -> dict:
    """Generate a briefing for a specific topic."""
    # Map common topics
    topic_map = {
        "crypto": "business",  # Crypto news often in business feeds
        "ai": "tech",  # AI in tech feeds
        "sports": None,  # Not in our feeds yet - could add ESPN later
    }
    
    mapped_topic = topic_map.get(topic.lower(), topic)
    return generate_briefing(mapped_topic)

# ─── Main ───────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="News Briefing Agent")
    parser.add_argument("--topic", "-t", type=str, default=None,
                       help="Topic: tech, business, crypto, ai, world, science")
    parser.add_argument("--format", "-f", type=str, default="text",
                       choices=["text", "json"],
                       help="Output format")
    parser.add_argument("--no-llm", action="store_true",
                       help="Skip LLM summarization")
    
    args = parser.parse_args()
    
    result = generate_briefing(args.topic, use_llm=not args.no_llm)
    
    if args.format == "json":
        print(json.dumps(result, indent=2, default=str))
    else:
        print(result["briefing"])
        print(f"\n📊 {result['items_count']} items processed in {result['elapsed']}s")
