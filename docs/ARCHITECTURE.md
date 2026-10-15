# Vegan Defender Bot - Architecture (June 2026 Verified)

Adapted from [AnimalSupportBot](https://github.com/veganhacktivists/animalsupportbot) (Reddit) → Twitter.

## Architecture: GetXAPI (Pay-per-call, ~$0.84/mo)
```
┌────────────────────────────────────────────────────────────┐
│                    GetXAPI (pay-per-call)                    │
│                                                            │
│  GET /twitter/tweet/advanced_search                          │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  ?query=("vegan" OR "plant-based") lang:en          │   │
│  │  &queryType=Latest      ← $0.001/call               │   │
│  │  Returns: tweet_id, text, author, metrics            │   │
│  └─────────────────────────────────────────────────────┘   │
│                            │                                 │
│                            ▼                                 │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  RESPONSE ENGINE (local)                            │   │
│  │  sentence-transformers → match myth → pick response  │   │
│  └─────────────────────────────────────────────────────┘   │
│                            │                                 │
│                            ▼                                 │
│  POST /twitter/tweet/create                                   │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  { auth_token, text, reply_to_tweet_id }            │   │
│  │  ← $0.002/call (no URL tax for source links)        │   │
│  └─────────────────────────────────────────────────────┘   │
└────────────────────────────────────────────────────────────┘
         │                                       │
         ▼                                       ▼
┌─────────────────┐                      ┌──────────────────┐
│ KNOWLEDGE BASE  │                      │ REPLY HISTORY    │
│ (YAML + MD)     │                      │ (SQLite DB)      │
└─────────────────┘                      └──────────────────┘
```

**Why GetXAPI (Verified June 2026):**
- Official X API Free tier: **DEAD** (removed Feb 2026)
- Official X Pay-per-use: **$0.20/post if reply contains a URL** — kills fact-based replies
- TweetAPI: $17/mo flat — overkill for 60 replies/month
- GetXAPI: ~$0.84/mo, no URL tax, $0.10 free credits, no subscription

## Backup: Bluesky AT Protocol (Free)
```
┌──────────────────────────────────────────────────────┐
│              Bluesky AT Protocol $0/mo                 │
│  ┌─────────────────┐    ┌───────────────────────┐    │
│  │ SEARCH + FILTER │───▶│ POST REPLY (write)    │    │
│  │ Free, unlimited │    │ Free, unlimited       │    │
│  └─────────────────┘    └───────────────────────┘    │
└──────────────────────────────────────────────────────┘
```

## Components

### 1. Monitor (`monitor.py`)
- Polls GetXAPI `advanced_search` every 15-60 minutes
- HTTP GET: `https://api.getxapi.com/twitter/tweet/advanced_search?query=...&queryType=Latest`
- Filters out:
  - Retweets
  - Tweets older than 24 hours
  - Accounts with < 50 followers
  - Tweets containing "bot" or "AI"
- Staging: stores candidate tweets in SQLite `queue` table (`data/replies.db`)

### 2. Response Engine (`engine.py`)
Adapted from AnimalSupportBot's NLP matching:
- Uses `sentence-transformers` (all-MiniLM-L6-v2) for semantic matching
- Knowledge base structure (YAML + Markdown, same as AnimalSupportBot):
  ```
  knowledge/
    myths/          # YAML files with trigger keywords
      plants_feel_pain.yaml
      vegan_expensive.yaml
    responses/      # Markdown files with response text
      plants_feel_pain.md
      vegan_expensive.md
  ```
- Each YAML file contains:
  ```yaml
  key: plants_feel_pain
  title: "Plants Feel Pain Myth"
  examples: ["plants feel pain", "vegan diet kills plants"]
  response_type: [fact, socratic]
  sources: ["https://peerj.com/articles/11102/"]
  enable_resp: true
  ```
- Matches tweet text to closest myth using cosine similarity
- Selects response: random choice from allowed response archetypes

### 3. Poster (`poster.py`)
- Posts replies via GetXAPI `tweet/create` endpoint
- HTTP POST: `https://api.getxapi.com/twitter/tweet/create`
- Body: `{ auth_token, text, reply_to_tweet_id }`
- Checks for duplicates (no reply to same tweet twice)
- Logs replies to SQLite (`replies.db`)
- Respects rate limits (exponential backoff on 429)

### 4. Approval Queue (`src/approve.py`)
- Stored in SQLite database `data/replies.db` (`queue` table) with fields:
  `tweet_id`, `tweet_text`, `author_handle`, `author_followers`, `response_text`, `response_type`, `myth_key`, `confidence`, `status`, `created_at`
- Rich CLI terminal UI:
  ```bash
  # View queue
  uv run python run.py queue
  uv run python run.py approve list

  # Approve specific or all items
  uv run python run.py approve <id>
  uv run python run.py approve --all

  # Reject an item
  uv run python run.py approve reject <id>
  ```

### 5. Knowledge Base (`knowledge/`)
Same structure as AnimalSupportBot:
- **myths/**: YAML files with trigger keywords, sources, metadata
- **responses/**: Markdown files with actual response text blocks
- Easy to extend: add new YAML + MD file, bot automatically loads them

## Data Flow
1. **Monitor** scans GetXAPI → finds tweet matching attack query
2. **Engine** matches tweet text against myth triggers using semantic embeddings
3. **Engine** selects response from response markdown (matching allowed archetype)
4. **Queue** adds response to SQLite `queue` table with status `pending`
5. **Human** reviews and approves queue candidates via `run.py approve`
6. **Poster** posts reply via GetXAPI `tweet/create` with `reply_to_tweet_id` → updates SQLite records to `posted`

## Rate Limit Handling
- GetXAPI: No documented rate limits (pay-per-call model)
- Monitor: 1 search per 15min = ~96 searches/day = ~2,880/month
- Poster: 2 replies/day = ~60/month
- Total: ~2,940 calls/month = ~$1.08/month
- Exponential backoff on any 429 errors (unlikely)

## Security
- GetXAPI API key stored in `.env` (gitignored)
- X `auth_token` stored in `.env` (from browser cookies, used for write ops)
- No hardcoded credentials
- Reply history stored locally (no PII sent to external services)
