# News Briefing Agent 📰

AI-powered daily news briefings on any topic.

## What It Does

Fetches news from multiple RSS sources (BBC, Reuters, NPR, Al Jazeera) and uses AI to generate concise, readable briefings on topics like:
- 🖥️ Technology
- 💼 Business & Finance  
- ₿ Cryptocurrency
- 🤖 Artificial Intelligence
- 🌍 World News
- 🔬 Science & Environment

## Pricing

- **$3 per briefing** (ACP fixed fee)
- Topics: tech, business, crypto, ai, world, science, or all

## Usage

```bash
# Install dependencies
pip install feedparser requests

# Run briefing
python news_briefing.py --topic tech

# With LLM summarization (MiniMax)
python news_briefing.py --topic all --format text

# JSON output for AI agents
python news_briefing.py --topic business --format json
```

## API

```python
from news_briefing import generate_briefing

result = generate_briefing(topic="tech")
# Returns: {"success": True, "briefing": "...", "items_count": 14, "elapsed": 0.5}
```

## Architecture

- **RSS Sources**: BBC World, Business, Tech + Reuters + NPR
- **LLM**: MiniMax-M2.7 for intelligent summarization
- **Fallback**: Simple headline aggregation if LLM unavailable
- **Cache**: 5-minute TTL to avoid hitting RSS rate limits

## ACP Integration

List on Virtuals ACP:
```bash
cd skills/virtuals-protocol-acp
npx tsx bin/acp.ts sell create news_briefing
```

## Cost to Run

- MiniMax API: ~$0.10 per briefing (very low usage)
- RSS feeds: FREE
- **Total: ~$3-5/month**

## Revenue Potential

- $3/briefing × 10/day = $90/day potential
- Subscription model: $15-30/month for unlimited

---

*Built 2026-04-05 by Ricciardo + Lindi*
