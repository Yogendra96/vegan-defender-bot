# Research Findings — June 2026 (Verified)

## 1. X API Status — VERIFIED (June 2026)

### Official X API
| Feature | Status | Source |
|---------|--------|--------|
| Free tier for new signups | **DEAD** — removed Feb 6, 2026 | [X Dev Forum](https://devcommunity.x.com/t/announcing-the-launch-of-x-api-pay-per-use-pricing/256476) |
| Legacy free users | Migrated to PPU with $10 voucher | X Dev Forum |
| Legacy Basic/Pro ($200/$5K) | Being phased out → PPU (May 2026) | X Dev Forum |
| Pay-per-use (PPU) | **Default** for all new developers | [docs.x.com](https://docs.x.com/overview) |
| PPU pricing | Read: $0.005/req, Write: $0.010/req | docs.x.com |
| PPU $500 voucher beta | **Expired** — no longer available (Mar 2026) | X Dev Forum |

### TweetAPI — Verified Read + Write
- **Can search tweets**: `client.explore.search(query="vegan", type="Latest")`
- **Can post replies**: `client.post.reply_post(auth_token=..., text=..., tweet_id=...)`
- **Requires authToken** for write operations (from browser cookies)
- **Python SDK**: `pip install tweetapi` — official, MIT license
- **Pro plan**: $17/mo, 100K requests, 60 req/min
- **Instant signup**: No approval needed, API key in seconds

### GetXAPI — Alternative (Pay-per-call)
- $0.001/call for reads (~20 tweets per call)
- $0.002/call for writes
- Also requires login cookies for writes
- $0.10 free credits at signup

## 2. Existing Bots — Architecture Analysis

### AnimalSupportBot (Vegan Hacktivists) — Recommended Base
- **Platform**: Reddit (adaptable to Twitter)
- **Architecture**: NLP matching + YAML/MD knowledge base
- **Knowledge structure**: `knowledge/myths/*.yaml` + `knowledge/responses/*.md`
- **Matching**: Nearest-neighbor classifier (sentence-transformers)
- **License**: MIT — open source, freely adaptable
- **Adaptation needed**: Reddit mentions → Twitter keyword scan via TweetAPI

### VegAssist
- **Platform**: Twitter
- **Architecture**: Simple retweet bot, humans reply manually
- **Not suitable**: Passive, no automated defense

### 5 Minutes 5 Vegans
- **Platform**: Web + Twitter
- **Architecture**: Scans tweets + provides human reply templates
- **Not suitable**: Human-in-loop, no automation

## 3. Alternative Platforms (Free APIs)

| Platform | API Model | Cost | Maturity | Notes |
|----------|-----------|------|----------|-------|
| Bluesky | AT Protocol | Free | Growing | Fully open, free API, no write restrictions |
| Mastodon | Mastodon API | Free | Mature | Federated, per-instance limits vary |
| Threads | Limited API | Free | Early | Not fully public yet |

## 4. Cost Scenarios (Verified June 2026)

| Scenario | Monthly Cost | Single Provider? | Status |
|----------|-------------|-----------------|--------|
| 🥇 TweetAPI Pro | **$17/mo** | ✅ Yes | ✅ Best value |
| 🥈 Official PPU | **~$4.80/mo** | ✅ Yes | ⚠️ Needs OAuth setup |
| 🥉 GetXAPI | **~$1/mo** | ✅ Yes | ⚠️ Needs cookies |
| **Bluesky** | **$0/mo** | ✅ Yes | ✅ Free, fallback |

## 5. Recommendations (June 2026)

### Architecture
- **Monitor + Post**: GetXAPI (pay-per-call, ~$0.84/mo) — CHEAPEST option
  - Search: `GET /twitter/tweet/advanced_search` ($0.001/call)
  - Reply: `POST /twitter/tweet/create` with `reply_to_tweet_id` ($0.002/call)
  - **No URL tax** — replies with source links cost the same as plain text
- **Match**: AnimalSupportBot's sentence-transformers + YAML/MD knowledge base
- **Fallback**: Bluesky AT Protocol (free, unlimited)

### Setup (Week 0.5)
1. Sign up at getxapi.com → get API key (instant, $0.10 free credits)
2. Get X `auth_token` from browser cookies (for write operations)
3. No SDK needed — just `pip install requests`
4. Buy credits when needed: $10 = 10,000 calls (~1 year of our bot)

### Key Pricing Detail
| Provider | Search | Reply (no link) | Reply (with link) |
|----------|--------|----------------|-------------------|
| GetXAPI | $0.001 | $0.002 | $0.002 ✅ |
| Official X | $0.005 | $0.015 | **$0.20** ❌ |
| TweetAPI | $17/mo | $17/mo | $17/mo |

The official X API's $0.20 URL tax makes GetXAPI the clear winner for fact-based replies with source links.

### Tools
- Python + uv (as per user preference)
- `requests` (lightweight, no SDK needed)
- `sentence-transformers` for NLP matching
- SQLite for reply history
- GitHub Actions for scheduling (free)
