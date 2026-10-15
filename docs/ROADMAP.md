# Vegan Defender Bot - Roadmap

## Current Status: V1 Pre-Launch & Credential Handoff
All core components (NLP engine, knowledge base, monitor, poster, database, approval CLI, tests, documentation, and GitHub Actions workflow) are implemented, verified, and passing. The remaining blocker to live execution is credential provisioning (`GETXAPI_KEY` and `X_AUTH_TOKEN`).

---

## Phase 0: API Access & Strategy (Completed)
- [x] Architecture decision locked: **GetXAPI** pay-per-call (~$0.84/mo for 60 replies, avoiding X's $0.20 URL tax on links)
- [x] Architecture specification and cost model documented
- [x] Fallback strategy evaluated (Bluesky AT Protocol)
- [ ] Account signup at **getxapi.com** → retrieve API key ($0.10 free credits) *(Blocked on owner)*
- [ ] Extract X `auth_token` cookie from browser session *(Blocked on owner)*

---

## Phase 1: Setup & Environment (Completed)
- [x] Python 3.11+ project managed with **uv** (`pyproject.toml`, `uv.lock`)
- [x] Dependencies installed (`sentence-transformers`, `requests`, `pyyaml`, `python-dotenv`, `rich`, `pytest`, `ruff`, `mypy`)
- [x] Project architecture established in `src/` (`config`, `engine`, `monitor`, `poster`, `db`, `approve`)
- [x] Attack search triggers defined in `src/config.py`
- [x] Automated setup verification script `scripts/setup.sh`

---

## Phase 2: Knowledge Base (Completed)
- [x] Knowledge base structure adapted from AnimalSupportBot: `knowledge/myths/` (YAML) and `knowledge/responses/` (Markdown)
- [x] 10 initial myth domains created with 37 distinct response options:
  - `plants_feel_pain` (Plant physiology, pain receptors)
  - `vegan_expensive` (Economics of plant staples)
  - `protein_myth` (Protein adequacy and sources)
  - `environment_myth` (GHG emissions, land use, deforestation)
  - `b12_deficiency` (Bacterial origin, livestock supplementation)
  - `humans_need_meat` (Human anatomy, comparative biology)
  - `soy_estrogen` (Phytoestrogens vs mammalian estrogen)
  - `almond_milk_water` (Comparative water footprints)
  - `animal_euthanasia` (Breeding cessation vs abandonment)
  - `meat_tastes_good` (Sensory pleasure vs ethical weight)
- [x] Responses categorized by archetype (`wit`, `socratic`, `fact`, `defense`)
- [x] Authoritative citations and DOIs embedded for all fact responses (FAO, WHO, Nature, PubMed, Oxford)

---

## Phase 3: Core Functionality (Completed)
- [x] `src/monitor.py`: GetXAPI advanced search integration with heuristic filtering (follower floor ≥50, age ≤24h, exclusion of bot/AI keywords)
- [x] `src/engine.py`: Local `sentence-transformers` NLP semantic similarity matching (`all-MiniLM-L6-v2`) against myth examples
- [x] `src/db.py`: SQLite storage (`data/replies.db`) managing `replies` history and `queue` staging
- [x] `src/poster.py`: Reply dispatch via GetXAPI `tweet/create` with `reply_to_tweet_id` and cookie auth
- [x] `run.py`: Unified CLI controller (`scan`, `queue`, `approve`, `post`)

---

## Phase 4: Approval Workflow (Completed)
- [x] Human-in-the-loop review workflow (`APPROVAL_MODE=manual`)
- [x] Rich terminal table interface (`src/approve.py`, `run.py approve list`)
- [x] Selective approval (`approve <id>`), batch approval (`approve --all`), and rejection (`reject <id>`)
- [x] Pending queue inspection (`run.py queue`)

---

## Phase 5: Code Quality & Polish (Completed)
- [x] Comprehensive unit test suite in `tests/` (`test_config.py`, `test_db.py`, `test_engine.py`)
- [x] `pytest` integration running in `uv` with 6/6 tests passing
- [x] Linting clean with `ruff` (`ruff check src/ run.py tests/`)
- [x] Static type checking passing with `mypy` (`mypy src/ run.py tests/ --ignore-missing-imports`)
- [x] MIT `LICENSE` added
- [x] `README.md` and `CONTRIBUTING.md` rewritten to accurately reflect working architecture
- [ ] Add exponential backoff for 429 rate limit responses in `poster.py`

---

## Phase 6: Deployment & Go-Live (In Progress)
- [x] GitHub Actions automated workflow created (`.github/workflows/bot.yml` scheduled every 4h)
- [ ] Repo name finalized (keep `vegan-defender-bot` or rename to candidate)
- [ ] Configure GitHub Secrets (`GETXAPI_KEY`, `X_AUTH_TOKEN`)
- [ ] Add bot disclosure label to X profile (compliance requirement)
- [ ] Execute first live test scan (`uv run python run.py scan`) and tune query sensitivity
- [ ] Review first candidate batch in queue and post initial 3–5 approved replies
- [ ] Confirm scheduled execution via GitHub Actions

---

## Future Enhancements (Post-V1 Backlog)
- [ ] Expand knowledge base with secondary myths (`vegans_are_preachy`, `bacon_though`, `vegan_diet_unhealthy`, `animal_testing_necessary`)
- [ ] Autonomous posting mode for very high confidence matches (>0.90 similarity)
- [ ] Image & meme OCR analysis (`pytesseract`)
- [ ] Sentiment & vulnerability guard (prevent replying to vulnerable/grieving accounts)
- [ ] Multi-language support (Spanish, French, German)
- [ ] Analytics dashboard (reply count, approval rates, engagement)
- [ ] Bluesky AT Protocol integration as secondary platform
