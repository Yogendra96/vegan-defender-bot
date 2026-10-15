# Vegan Defender Bot - Specification

## Purpose
Automated Twitter bot that defends veganism, animal rights, and environmental causes against attacks using witty, socratic, fact-based replies. Bot replies *only* to attacks (not proactive), maintaining respectful but sharp tone.

## Goals
1. Detect tweets attacking veganism/animal rights/environment
2. Reply with witty + socratic + factual responses
3. Avoid harassment, personal attacks, or terms-of-service violations
4. Operate within realistic API constraints

## Scope
### In Scope
- Twitter/X platform (API v2 and/or third-party API for reads)
- Replies to tweets containing anti-vegan/anti-environment keywords
- Response types: witty, socratic, factual, defense
- Manual approval queue (optional auto-post later)
- Knowledge base of responses with tags

### Out of Scope (V1)
- Multi-platform (Reddit, Instagram, etc.)
- Proactive posting/tweeting
- Auto-follow/like/retweet
- Image/video analysis (text-only V1)

## Detection Triggers
### Keywords (case-insensitive)
- **Vegan attacks**: "vegan", "plant-based", "veganism is", "vegans are"
- **Animal cruelty**: "animal rights", "factory farm", "slaughterhouse"
- **Environment**: "climate change is", "animal agriculture", "greenhouse gas"
- **Defense triggers**: "can't survive without meat", "plants feel pain", "vegan is expensive"

### Filter Rules
- Ignore tweets from accounts with < 50 followers (reduce spam)
- Ignore tweets older than 24 hours
- Ignore retweets (reply to original content only)
- Skip if tweet contains "bot" or "AI" (avoid bot wars)

## Response Types
| Type | Description | Example |
|------|-------------|---------|
| witty | Sharp, clever comebacks | "You've got punchlines but no sources..." |
| socratic | Question-based self-reflection | "What's the funniest part of your joke?" |
| fact | Source-backed statements | "14.5% global emissions = animal agriculture (FAO)" |
| defense | Direct counterargument | "They've saved thousands of lives. You've ended thousands." |

## Response Selection
- Match tweet to response type based on keyword category
- Random selection from matching responses (avoid repetition)
- Max 280 characters (Twitter limit)
- Include source link for fact-type responses

## June 2026 API Reality (Verified)

### BREAKING: X API Free Tier is DEAD
- **Feb 6, 2026**: Pay-per-use became default for new signups
- **Legacy free users** got one-time $10 voucher
- **No free tier** for new developers
- **URL tax**: Official X charges **$0.20/post if reply contains a URL** (April 2026)

### Official X API Pay-Per-Use
| Operation | Cost | With Link |
|-----------|------|-----------|
| Read (search) | $0.005/req | — |
| Write (reply, no link) | $0.015/req | — |
| **Write (reply WITH link)** | **$0.20/req** | ⚠️ Our fact replies |
| User lookup | $0.010/req | — |

**Real cost for our bot (60 replies, ~half with source links):**
- 720 searches × $0.005 = $3.60
- 30 linkless replies × $0.015 = $0.45
- **30 linked replies × $0.20 = $6.00**
- **Total: ~$10.05/month**

### TweetAPI (Third-Party — Subscription)
| Plan | Cost | Requests | Write |
|------|------|----------|-------|
| Pro | $17/mo | 100K | ✅ `client.post.reply_post()` |
| Ultra | $57/mo | 500K | ✅ |
| Mega | $197/mo | 2M | ✅ |

### GetXAPI (Third-Party — Pay-per-call) ✅ CHEAPEST
| Operation | Cost | Our Volume | Cost |
|-----------|------|-----------|------|
| Read (advanced_search) | $0.001/call | 720 | $0.72 |
| Write (create with `reply_to_tweet_id`) | $0.002/call | 60 | $0.12 |
| **Total** | | | **~$0.84/mo** |

**No URL tax** — links cost the same $0.002. $0.10 free credits at signup. No subscription.

### Cost Comparison (60 replies/month, ~half with source links)

| Provider | Monthly Cost | Link Cost |
|----------|-------------|-----------|
| 🥇 **GetXAPI** | **~$0.84/mo** | $0.002 (no tax) |
| 🥈 Official X API PPU | **~$10/mo** | $0.20/post with link |
| 🥉 TweetAPI Pro | **$17/mo** | flat rate |
| Bluesky AT | **$0/mo** | free (different platform) |

### Recommended Approach: GetXAPI
```
┌─────────────────────────────────────────────────┐
│              GetXAPI (pay-per-call)               │
│                                                  │
│  SEARCH:  GET /twitter/tweet/advanced_search      │
│           ?query=vegan&queryType=Latest           │
│           $0.001/call                             │
│                                                  │
│  REPLY:   POST /twitter/tweet/create              │
│           { text: "...", reply_to_tweet_id: id }  │
│           $0.002/call                             │
│                                                  │
│  Total: ~$0.84/month + $0.10 free credits        │
└─────────────────────────────────────────────────┘
```

### Python Example (GetXAPI)
```python
import requests

API_KEY = "your_getxapi_key"

# 1. Search for attack tweets
search = requests.get(
    "https://api.getxapi.com/twitter/tweet/advanced_search",
    params={"query": "vegans are OR veganism is", "queryType": "Latest"},
    headers={"Authorization": f"Bearer {API_KEY}"}
).json()

tweet_id = search["data"][0]["id"]
tweet_text = search["data"][0]["text"]

# 2. Generate witty+socratic response
response_text = pick_best_response(tweet_text)  # from knowledge base

# 3. Reply (requires auth_token from browser cookies)
reply = requests.post(
    "https://api.getxapi.com/twitter/tweet/create",
    json={
        "auth_token": "your_x_auth_token",
        "text": response_text,
        "reply_to_tweet_id": tweet_id
    },
    headers={"Authorization": f"Bearer {API_KEY}"}
).json()
```

## Tech Stack
- **Language**: Python (managed with `uv`)
- **API Client**: `requests` (direct REST to GetXAPI)
- **NLP Matching**: `sentence-transformers` (`all-MiniLM-L6-v2` cosine similarity)
- **Scheduling**: GitHub Actions cron workflow (`.github/workflows/bot.yml`)
- **Storage**: YAML + Markdown for knowledge base, SQLite for reply history and staging queue (`data/replies.db`)
- **Testing & Quality**: `pytest`, `ruff`, `mypy`

## Approval Flow (V1)
1. Bot detects trigger tweet (via GetXAPI `advanced_search`)
2. Generates response (NLP match + random selection from knowledge base)
3. Adds to approval queue (SQLite `queue` table in `data/replies.db`)
4. User reviews + approves/rejects via Rich terminal CLI (`uv run python run.py approve`)
5. Approved responses posted (via GetXAPI `tweet/create` with `reply_to_tweet_id`)

## Future Considerations
- Bluesky AT Protocol as primary/free alternative
- Auto-post after confidence threshold
- Image detection (OCR for meme text)
- Sentiment analysis to avoid overly aggressive replies
- Multi-language support
- Bot label compliance (X requires bot labels)
