# Vegan Defender Bot - Roadmap (June 2026 Verified)

## Phase 0: Setup API Access (Week 0.5)
**Verdict (June 2026):**
- X API Free tier: DEAD
- Official PPU: $0.20/post if reply has a URL — kills fact-based replies
- 🥇 **GetXAPI** at ~$0.84/mo — cheapest, no URL tax

- [ ] Sign up at **getxapi.com** → get API key instantly ($0.10 free credits)
- [ ] No subscription needed — pay-per-call (~$0.84/mo for our bot)
- [ ] Get X `auth_token` from browser cookies (Settings → Security → Cookies)
- [ ] No SDK needed — just `pip install requests`
- [ ] **Verify**: Test search + reply with a single curl/python call
- [ ] **Backup**: Bluesky AT Protocol ($0/mo) if X becomes too expensive

## Phase 1: Setup & Research (Week 1)
- [ ] Get API keys (chosen tier)
- [ ] Set up Python project with `uv` (pyproject.toml)
- [ ] Install dependencies: `tweepy`, `requests`, `sentence-transformers`, `python-dotenv`
- [ ] Create project structure (monitor, engine, poster modules)
- [ ] Write `triggers.yaml` (keyword list)

## Phase 2: Knowledge Base (Week 2)
- [ ] Adapt AnimalSupportBot's knowledge base structure
- [ ] Create 10 initial myths (YAML + MD files):
  - Plants feel pain
  - Vegan is expensive
  - Can't get protein
  - Animal agriculture isn't bad for environment
  - Vegans are preachy
  - Bacon though
  - Humans are designed to eat meat
  - Vegan diet is unhealthy
  - Plants have feelings too
  - Animal testing is necessary
- [ ] Write witty + socratic + factual responses for each myth
- [ ] Add sources (FAO, WHO, PubMed links)

## Phase 3: Core Functionality (Week 3)
- [ ] Implement `monitor.py` (Twitter search + filtering)
- [ ] Implement `engine.py` (NLP matching + response selection)
- [ ] Implement `poster.py` (Twitter API v2 reply posting)
- [ ] Add reply history (SQLite)
- [ ] Test with manual tweet triggers

## Phase 4: Approval Queue (Week 4)
- [ ] Build simple CLI approval tool (`approve.py`)
- [ ] Add `queue.json` for pending responses
- [ ] Test full flow: detect → queue → approve → post
- [ ] Add logging (success/failure rates)

## Phase 5: Testing & Polish (Week 5)
- [ ] Test edge cases (rate limits, 429 errors)
- [ ] Add exponential backoff for API errors
- [ ] Verify no TOS violations (no harassment, personal attacks)
- [ ] Test response variety (no repetition)
- [ ] Document setup in `README.md`

## Phase 6: Deploy (Week 6)
- [ ] Choose hosting: GitHub Actions (free) or Railway ($5/mo)
- [ ] Set up cron job (every 15min scan)
- [ ] Add bot label to Twitter account (compliance)
- [ ] Monitor first 10 replies for quality
- [ ] Adjust response tone based on feedback

## Phase 7: Bluesky Fallback (Week 7 — if X fails)
- [ ] Create Bluesky account
- [ ] Build Bluesky monitor (AT Protocol is free, no API costs)
- [ ] Adapt response engine for Bluesky
- [ ] Run both X + Bluesky in parallel

## Future Enhancements (Post-V1)
- [ ] Auto-post for high-confidence matches (>0.9 similarity)
- [ ] Image + meme text detection (OCR with `pytesseract`)
- [ ] Sentiment analysis (avoid aggressive replies to vulnerable users)
- [ ] Multi-language support (Spanish, French, German)
- [ ] Upgrade to Basic API tier ($200/mo) for higher volume
- [ ] Web UI for knowledge base management
- [ ] Analytics dashboard (reply counts, engagement rates)
- [ ] Mastodon integration (free API)

## Success Metrics
- 30-60 replies/month (within budget: $0-217/mo)
- 0 TOS violations / account bans
- Response variety: no repeated responses within 7 days
- Approval rate: >80% (if using queue)
- Engagement: >10% like/retweet rate on replies
