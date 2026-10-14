# Vegan Defender Bot — TOTAL HANDOVER

**Version:** 2.0 (definitive) · **Date:** 2026-10-15 · **Repo commit:** `f261a4e` (+ this doc)
**Purpose:** A complete, self-contained briefing. A fresh agent should be able to resume this project using ONLY this document.

---

## 0. TL;DR FOR THE NEXT AGENT

- This is a **reactive** Twitter/X bot that replies to anti-vegan / anti-animal / anti-environment tweets with witty, socratic, and fact-based responses.
- **The entire codebase is built and works locally.** NLP engine verified, lint clean, types clean, setup script passes, repo pushed.
- **The ONLY blocker to going live is credentials:** a GetXAPI key and an X `auth_token`, neither of which is in `.env` yet.
- **Do not touch the poster path until the owner reviews at least one batch of real replies.** `APPROVAL_MODE=manual` is intentional.
- **Beware: `README.md` and `CONTRIBUTING.md` are STALE** (they describe an abandoned Twitter-API-v2/tweepy design). Trust `docs/ARCHITECTURE.md`, `docs/SPEC.md`, and the actual `src/` code instead. See §12.

---

## 1. MISSION & PRODUCT PHILOSOPHY

**Mission:** Defend veganism, animal rights, and the environment by replying to attack tweets — with wit, Socratic questioning, and cited facts. The goal is persuasion via psychological jiu-jitsu, **never harassment**.

**Hard rules:**
1. **Reactive only.** Never post original content. Never follow, like, retweet, DM, or initiate.
2. **Reply only to attacks.** Not to neutral mentions, not to genuine questions from curious people.
3. **No harassment.** No personal attacks, no pile-ons, no tagging third parties. The reply targets the *argument*, not the person.
4. **Stay within X ToS.** Volume deliberately low (~60 replies/month).
5. **Cite real sources** for fact-type replies (FAO, WHO, PubMed, Nature, Harvard, Oxford). Links cost the same as plain text via GetXAPI.

**Tone — the four response archetypes:**

| Type | Intent | Style |
|------|--------|-------|
| `wit` | Disarm with humor | Sharp, clever, slightly absurd |
| `socratic` | Make them think | A single pointed question |
| `fact` | Overwhelm with evidence | Statistic + source link |
| `defense` | Direct counter | Firm moral/ethical counterpunch |

**Example of house voice** (from `knowledge/responses/protein_myth.md`):
> "The world's strongest animals — elephants, gorillas, rhinos, bulls — all eat plants. But sure, *you* need meat for protein. The 300kg gorilla would like a word about your 'protein deficiency' theory."

**Example fact reply** (from `environment_myth.md`):
> "FAO: Animal agriculture contributes 14.5% of global greenhouse gas emissions — more than the entire transportation sector combined... Source: https://www.fao.org/news/story/en/item/197623/icode/"

**Success metrics** (from `docs/ROADMAP.md`):
- 30–60 replies/month, within budget ($0–217/mo; currently ~$0.84/mo)
- 0 TOS violations / bans
- No repeated response within 7 days
- Approval rate >80% (when using queue)

---

## 2. REPOSITORY & ENVIRONMENT FACTS

| Fact | Value |
|------|-------|
| Local project path | `/Users/yogibairagi/Developer/vegan-defender-bot` |
| Git remote (origin) | `https://github.com/Yogendra96/vegan-defender-bot.git` |
| Branch | `main` |
| Commits | `ca2eb37` scaffold → `f261a4e` handover doc |
| Visibility | **PUBLIC** |
| Platform | macOS (darwin), Apple Silicon |
| Python | 3.12 (managed by uv) |
| Package manager | **uv** (NOT pip, NOT poetry) |
| GitHub CLI | `gh` v2.92.0, authenticated as `Yogendra96` |
| gh token scopes | `repo`, `workflow`, `read:org`, `gist`, `delete_repo`, `user` |

⚠️ **Critical path note:** The workspace root `/Users/yogibairagi/Developer` is **NOT** a git repo. The git repo is the subfolder `vegan-defender-bot/`. Always `cd /Users/yogibairagi/Developer/vegan-defender-bot` before running git or project commands.

---

## 3. THE API PROVIDER DECISION (do not relitigate without new data)

This was researched and locked in. Summary of `docs/RESEARCH_FINDINGS.md` + `docs/SPEC.md`:

**Verified state of X's API as of 2026:**
- **Free tier is DEAD** — removed **Feb 6, 2026**. New developers get Pay-Per-Use (PPU) by default.
- Legacy free users received a one-time $10 voucher. The $500 beta voucher expired Mar 2026.
- Legacy Basic ($200) / Pro ($5,000) tiers being phased out into PPU (May 2026).
- **PPU URL tax:** Official X charges **$0.20 per post that contains a URL**. Our fact replies always contain source URLs → ruinous.

**Cost comparison for ~60 replies/month (half with links):**

| Provider | Monthly cost | Link reply cost |
|----------|-------------|-----------------|
| 🥇 **GetXAPI** *(chosen)* | **~$0.84** | $0.002 (no tax) |
| 🥈 Official X PPU | ~$10 | **$0.20** ❌ |
| 🥉 TweetAPI Pro | $17 flat | included |
| Bluesky AT Protocol | $0 | free (different platform) |

**GetXAPI specifics:**
- Base URL: `https://api.getxapi.com`
- Search: `GET /twitter/tweet/advanced_search` — **$0.001/call**, returns ~20 tweets
- Reply: `POST /twitter/tweet/create` — **$0.002/call**, body `{auth_token, text, reply_to_tweet_id}`
- Auth: `Authorization: Bearer <GETXAPI_KEY>` header
- Writes additionally require the X **`auth_token`** cookie (not OAuth) in the request body
- $0.10 free credits at signup, no credit card, no subscription
- $10 of credits ≈ 10,000 calls ≈ ~1 year of this bot

**Fallback:** Bluesky AT Protocol (free, unlimited, 43M users) — **not implemented**. Weaker search, smaller audience, fewer vegan attacks. Documented in `docs/ARCHITECTURE.md`.

---

## 4. ARCHITECTURE & DATA FLOW

```
┌──────────────────────────────────────────────────────────────┐
│                        GetXAPI (pay-per-call)                 │
│  GET /twitter/tweet/advanced_search  ?query=…&queryType=Latest│
│                          $0.001/call                          │
└───────────────────────────────┬──────────────────────────────┘
                                ▼
        src/monitor.py  — apply filters (followers / age / retweet / bot-words)
                                ▼
        src/engine.py   — sentence-transformers cosine match vs myth examples
                                ▼
        knowledge/myths/*.yaml + knowledge/responses/*.md  (37 responses)
                                ▼
        src/db.py       — INSERT into `queue` (status=pending)
                                ▼
        src/approve.py  — HUMAN reviews via CLI (list / approve / reject)
                                ▼
        src/poster.py   — POST /twitter/tweet/create  {auth_token,text,reply_to_tweet_id}
                          $0.002/call, no URL tax
                                ▼
        src/db.py       — UPDATE `replies` (status=posted) + dedupe guard
```

**Dedupe:** `monitor.py` skips any tweet already in `replies` or already `pending` in `queue`. `replies.tweet_id` is `UNIQUE`.

**Match threshold:** cosine similarity ≥ `0.3` (`src/engine.py::ResponseEngine.match`). Below → no reply.

**Response selection:** each myth declares preferred `response_type` (list). Engine filters that myth's response blocks to the matching type(s), then `random.choice` for variety.

---

## 5. FILE-BY-FILE INVENTORY

### Entry point
- **`run.py`** — CLI dispatcher. Commands: `scan`, `post`, `queue`, `approve [list|approve <id>|approve --all|reject <id>]`. Uses `rich` for output. Loads `.env` before importing `src.*`.

### Package `src/`
- **`src/config.py`** — `Config` class + `config` singleton. Loads `.env` via `python-dotenv`. Defines endpoints, 15 attack queries, filters, paths, thresholds. Key constants: `MIN_FOLLOWER_COUNT=50`, `MAX_TWEET_AGE_HOURS=24`, `EXCLUDE_WORDS={"bot","ai","chatgpt"}`, `MAX_CANDIDATES_PER_RUN=10`.
- **`src/engine.py`** — Loads all `myths/*.yaml` + matching `responses/*.md`. Parses MD blocks (`## Title`, `**Type:**`, `**Tags:**`, body). Encodes examples with `all-MiniLM-L6-v2` (cached module global). `match()` → best myth + chosen response + confidence. `select_response()` adds optional type preference.
- **`src/monitor.py`** — `search_getxapi()` hits GetXAPI. `_is_valid_tweet()` applies filters. `scan_and_queue()` iterates the 15 queries, respects `MAX_CANDIDATES_PER_RUN`, dedupes, writes to queue. Tolerates per-query `requests.RequestException` (continues).
- **`src/poster.py`** — `post_reply()` POSTs to `/twitter/tweet/create` with `auth_token`. `post_approved_replies()` approves+posts pending queue items, marks `posted`/`failed`.
- **`src/db.py`** — `ReplyDatabase` (SQLite: `replies` + `queue` tables; methods: `is_already_replied`, `is_already_queued`, `add_to_queue`, `get_pending_queue`, `approve_reply`, `mark_posted`, `reject_reply`) and a `JsonQueue` helper (unused by main flow, kept for reference).
- **`src/approve.py`** — Rich CLI approval UI. `list_queue`, `approve_by_id`, `reject_by_id`, `approve_all(confirm=True)`, `cli()`.
- **`src/__main__.py`** — delegates to approve CLI.
- **`src/__init__.py`** — empty.

### Knowledge base `knowledge/` (10 myths, 37 responses)
- **`knowledge/myths/<key>.yaml`** — fields: `key`, `title`, `examples[]` (trigger phrases for embeddings), `response_type[]`, `sources[]`, `enable_resp`.
- **`knowledge/responses/<key>.md`** — response blocks. Format:
  ```markdown
  ## Block title
  **Type:** wit
  **Tags:** funny, logic

  Body text, optionally with inline https://source links.
  ```
  `<key>` in both files MUST match. Files are auto-discovered.

**Full myth inventory (key → triggers):**

| # | key | Triggers (examples) |
|---|-----|---------------------|
| 1 | `plants_feel_pain` | plants feel pain · vegan diet kills plants · plants have feelings too · plants scream · eating plants is killing |
| 2 | `vegan_expensive` | vegan is expensive · can't afford vegan food · being vegan costs too much · veganism is elitist · only rich can be vegan |
| 3 | `protein_myth` | where do you get your protein · vegans don't get enough protein · plant protein is incomplete · need meat for protein · vegan protein deficiency |
| 4 | `environment_myth` | animal ag doesn't cause climate change · cows aren't destroying the planet · regenerative grazing is good · livestock emissions are natural · veganism won't save the planet |
| 5 | `b12_deficiency` | vegans are b12 deficient · b12 deficiency vegan · can't get b12 on a vegan diet · vegans need supplements · no natural b12 in plants |
| 6 | `humans_need_meat` | humans need meat to survive · human biology requires meat · can't survive without meat · we evolved to eat meat · canine teeth prove it · bodies need animal products |
| 7 | `soy_estrogen` | soy estrogen man boobs · soy feminizes men · tofu contains estrogen · soy is bad for men · soy makes you gay |
| 8 | `almond_milk_water` | almond milk uses too much water · vegan almond milk water waste · dairy uses less water · almond farming bad for environment · veganism uses more water |
| 9 | `animal_euthanasia` | if everyone went vegan animals overpopulate · cows go extinct if we stop eating them · farm animals need us · what happens to the animals if we go vegan · veganism causes more suffering |
| 10 | `meat_tastes_good` | meat tastes too good to give up · veganism is a personal choice · I like meat too much · vegan food is bland · I could never give up cheese · you can't make me stop eating meat |

*(Note: `docs/ROADMAP.md` proposed slightly different myths — "vegans are preachy", "bacon though", "animal testing is necessary" — which were NOT built. See §14 for backlog.)*

### Deployment & tooling
- **`.github/workflows/bot.yml`** — two jobs. `scan` runs on cron `0 */4 * * *` (every 4h) + manual dispatch; installs uv, caches HF model, runs `run.py scan`, uploads `data/replies.db` as artifact. `post` job depends on scan, downloads artifact, runs `run.py post`. Secrets: `GETXAPI_KEY`, `X_AUTH_TOKEN`. Var: `MAX_SCAN_COUNT`.
- **`scripts/setup.sh`** — installs uv if missing, `uv sync`, creates `.env` from example if absent, verifies NLP engine with 3 sample matches. Executable (`chmod +x`).
- **`pyproject.toml`** — name `vegan-defender-bot`, requires-python `>=3.11`. Deps: `requests`, `sentence-transformers`, `pyyaml`, `python-dotenv`, `rich`. Dev group: `ruff`, `mypy`. `[tool.uv] package = true`. Script entry: `vegan-defender = "run:main"`.
- **`uv.lock`** — committed (51 packages).
- **`.gitignore`** — ignores `.env`, `.DS_Store`, `__pycache__/`, `*.pyc`, `*.db` + journal/WAL, `dist/`, `*.egg-info/`, `.venv/`, `.ruff_cache/`, `data/queue.json`, `data/replies.db`.

### Docs `docs/`
- **`SPEC.md`** — specification, detection triggers, June-2026 API reality, response types, approval flow.
- **`ARCHITECTURE.md`** — GetXAPI flow, component breakdown, rate-limit math, security.
- **`ROADMAP.md`** — 8 phases (0–7) + future enhancements.
- **`RESEARCH_FINDINGS.md`** — verified API data, existing-bot analysis, platform alternatives, cost scenarios.
- **`HANDOVER.md`** — this file.

### Repo root
- **`README.md`** — ⚠️ **STALE** (see §12).
- **`CONTRIBUTING.md`** — ⚠️ **STALE** (see §12).

---

## 6. CURRENT COMPLETION STATUS

### ✅ Done & verified
| Item | Evidence |
|------|----------|
| uv project + deps installed | `uv sync` succeeds, 51 packages |
| NLP engine | 10 myths load; sample matches 0.97–1.00 confidence |
| Knowledge base | 10 YAML + 10 MD = 37 response blocks |
| Monitor / engine / poster / db | implemented |
| Approval CLI | implemented, `rich` tables |
| GitHub Actions workflow | `.github/workflows/bot.yml` |
| Setup script | `scripts/setup.sh` runs end-to-end |
| Lint | `ruff check` → "All checks passed!" |
| Types | `mypy` → "Success: no issues found in 9 source files" |
| Git | initialized, 2 commits, pushed to `origin/main` |
| Docs | SPEC, ARCHITECTURE, ROADMAP, RESEARCH_FINDINGS, HANDOVER |

### ⏳ Not done
| Item | Blocker |
|------|---------|
| Repo rename | owner undecided (§13) |
| GetXAPI key | owner must sign up |
| X `auth_token` | owner must extract from browser |
| GitHub secrets | needs values above |
| First live scan | needs key |
| Auto-post enablement | deliberately deferred |
| Bot label on X | **compliance gap** — not handled (§15) |
| `LICENSE` file | referenced by README, **does not exist** (§15) |
| Tests (`tests/`) | referenced by README/CONTRIBUTING, **do not exist** (§15) |

---

## 7. CRITICAL PATH — WHAT TO DO NEXT

Execute in this exact order:

1. **Resolve repo name** — ask owner (see §13). If renaming:
   ```bash
   cd /Users/yogibairagi/Developer/vegan-defender-bot
   gh repo rename <new-name> --repo Yogendra96/vegan-defender-bot
   git remote set-url origin https://github.com/Yogendra96/<new-name>.git
   git remote -v   # verify
   ```
2. **GetXAPI key** — owner signs up at https://getxapi.com → put into `.env` as `GETXAPI_KEY=…`
3. **Extract X `auth_token`** — owner logs into X.com → DevTools → Application/Storage → Cookies → `https://x.com` → copy `auth_token` value → `.env` as `X_AUTH_TOKEN=…`
4. **GitHub secrets** (from repo dir):
   ```bash
   gh secret set GETXAPI_KEY
   gh secret set X_AUTH_TOKEN
   gh secret list   # verify
   ```
5. **First live scan** locally:
   ```bash
   uv run python run.py scan
   uv run python run.py queue
   ```
   Review candidates with the owner. Expect false positives on first run.
6. **Tune** `src/config.py::ATTACK_QUERIES` and/or the `0.3` threshold in `src/engine.py` based on what you saw.
7. **Approve one reply** and verify it renders correctly on X:
   ```bash
   uv run python run.py approve <id>
   ```
8. **Push** `.env` changes are NOT pushed (gitignored). Confirm workflow runs on GitHub (Actions tab).
9. **Only then** consider `APPROVAL_MODE=auto` — and only after the owner explicitly approves.

---

## 8. COMMAND REFERENCE

```bash
cd /Users/yogibairagi/Developer/vegan-defender-bot

# Environment
uv sync                                             # install/refresh deps
bash scripts/setup.sh                               # full setup + NLP self-test

# Bot operations
uv run python run.py scan                           # search X → queue candidates
uv run python run.py queue                          # list pending candidates
uv run python run.py post                           # post all approved
uv run python run.py approve list                   # rich table of pending
uv run python run.py approve <id>                   # approve + post one
uv run python run.py approve --all                  # approve + post everything (confirms)
uv run python run.py reject <id>                    # reject one

# Quality gates
uv run ruff check src/ run.py
uv run mypy src/ run.py --ignore-missing-imports

# Git
git add -A && git commit -m "…" && git push

# GitHub
gh repo view --web
gh secret set GETXAPI_KEY
gh run list --workflow=bot.yml
```

---

## 9. ENVIRONMENT VARIABLES

**`.env` (gitignored) — currently has EMPTY key/token:**

| Var | Current | Notes |
|-----|---------|-------|
| `GETXAPI_KEY` | **empty** | from getxapi.com |
| `X_AUTH_TOKEN` | **empty** | browser cookie; expires periodically |
| `BOT_USERNAME` | `vegan_defender_bot` | display only, not used in code paths yet |
| `APPROVAL_MODE` | `manual` | keep manual |
| `MAX_SCAN_COUNT` | `50` | read in config |
| `SCAN_INTERVAL_MINUTES` | `15` | read in config |
| `REPLY_DB_PATH` | `data/replies.db` | sqlite file |
| `QUEUE_PATH` | `data/queue.json` | legacy JSON queue path |

`.env.example` mirrors this with comments. **Never commit `.env`.**

---

## 10. HOW TO EXTEND

### Add a new myth (no code changes needed)
1. Create `knowledge/myths/<key>.yaml`:
   ```yaml
   key: vegans_are_preachy
   title: "Vegans Are Preachy"
   examples: ["vegans are preachy", "vegans force their views", "vegans are annoying"]
   response_type: [wit, socratic, defense]
   sources: []
   enable_resp: true
   ```
2. Create `knowledge/responses/<key>.md`:
   ```markdown
   ## Mirror, mirror
   **Type:** socratic
   **Tags:** socratic, logic

   If asking you to stop paying for suffering is "preachy," what do you call paying for it?
   ```
3. Test:
   ```bash
   uv run python -c "from src.engine import ResponseEngine; print(ResponseEngine().match('vegans are so preachy'))"
   ```
   The engine auto-loads both files.

### Add a search trigger
Edit `ATTACK_QUERIES` in `src/config.py`.

### Tune sensitivity
Change the `0.3` floor in `src/engine.py::match`. Lower = more replies (more false positives); higher = stricter.

---

## 11. KNOWN GOTCHAS & WARNINGS

1. **`X_AUTH_TOKEN` expires.** When writes start returning auth errors, the fix is re-extracting the cookie — not a code change. Put this in the runbook.
2. **Never revive the old OAuth/tweepy path.** That design predates the Feb-2026 X pricing change and the $0.20 URL tax. The code and `.env.example` are correct; `README.md` is not.
3. **macOS `.DS_Store` files reappear** in root, `knowledge/`, `src/`. Already gitignored. Delete opportunistically; do not commit.
4. **`src/vegan_defender_bot.egg-info/`** is generated by the editable install. Gitignored.
5. **First NLP run downloads ~90 MB** (`all-MiniLM-L6-v2`) into `~/.cache/huggingface`. CI caches it; it's a one-time local delay.
6. **`data/replies.db` is gitignored** — the GitHub Actions `post` job relies on the artifact handoff from the `scan` job. Verify that artifact flow if replies stop posting in CI.
7. **Keep volume low** (≤60 replies/month). Aggressive volume risks X rate limits and account flags.
8. **Bot labeling not done** — X requires automated accounts to disclose. Compliance gap (§15).
9. **The 15 search queries are untuned proxies.** Expect false positives on the first live run — plan to iterate.
10. **`JsonQueue` in `src/db.py` is dead code** kept for reference; the live path uses SQLite.

---

## 12. ⚠️ STALE DOCUMENTATION (ACTIVE LANDMINE)

`README.md` and `CONTRIBUTING.md` were written for an **abandoned first design** (Official Twitter API v2 + OAuth 1.0a + `tweepy`). They are **inconsistent with the working code** in these ways:

| README/CONTRIBUTING says | Reality |
|--------------------------|---------|
| `TWITTER_API_KEY`, `TWITTER_ACCESS_TOKEN`, etc. | `GETXAPI_KEY`, `X_AUTH_TOKEN` |
| Twitter Developer Portal + OAuth 1.0a | GetXAPI + browser cookie |
| Package `vegan_defender_bot/` | Package is `src/` |
| `python -m vegan_defender_bot.monitor` | `uv run python run.py scan` |
| Knowledge MD uses `---` frontmatter blocks | Actual format uses `## Title` / `**Type:**` |
| YAML uses `response_types` / `enable` | Actual keys: `response_type` / `enable_resp` |
| Mentions `triggers.yaml`, `queue.py`, `database.py`, `history.py`, `tests/` | These do not exist |
| "Stay within free tier (500 posts/month)" | **Free tier is dead** |
| `tweepy` credit | Not used; raw `requests` |

**Recommended action:** Either (a) mark both files as historical, (b) rewrite them to match `src/`, or (c) delete `CONTRIBUTING.md` and rewrite `README.md`. Do not let a new agent trust them. Flag this to the owner — it's the single biggest knowledge hazard in the repo.

---

## 13. OPEN DECISIONS (need owner input)

1. **Repo name.** Owner rejected `vegan-defender-bot` as "too in your face vegan." Candidates offered, none chosen:
   - Witty: `leaf-counter`, `bean-counter`, `shortcut-bot`, `roots-reply`
   - Method-focused: `counterpoint-bot`, `question-master`, `why-bot`, `think-twice`
   - Environmental: `canopy-bot`, `well-spring`, `green-mirror`
   - Fact/science: `citation-bot`, `peer-bot`, `source-bot`, `margin-bot`
   - Short: `stem-bot`, `root-bot`, `oak-bot`, `true-grit`
   **Do not rename without an explicit choice.**
2. **Auto-post?** Owner has not decided. Default stays `manual`.
3. **Bluesky fallback?** Researched, not built. Owner hasn't requested it.

---

## 14. BACKLOG / FUTURE (from `docs/ROADMAP.md`)

**Near-term:**
- Myths proposed but not built: `vegans_are_preachy`, `bacon_though`, `vegan_diet_unhealthy`, `animal_testing_necessary`
- Rewrite stale README/CONTRIBUTING (§12)
- Add `LICENSE` (MIT claimed, file missing)
- Add `tests/` (referenced but absent)
- Add exponential backoff for 429s in `poster.py` (planned, not implemented)

**Longer-term:**
- Auto-post for high-confidence matches (>0.9)
- Image/meme OCR (`pytesseract`)
- Sentiment guard (avoid piling on vulnerable users)
- Multi-language (ES/FR/DE)
- Analytic dashboard
- Mastodon integration
- Bluesky AT Protocol implementation

---

## 15. COMPLIANCE & RISKS

- **X bot labeling is required** and **not yet done.** The bot account must disclose automation (profile label/bio). Raise before sustained use.
- **Terms of Service:** automated replies are permitted but abuse/spam is not. Keep volume low, keep replies single and non-repetitive.
- **`X_AUTH_TOKEN` is a session secret.** Treat like a password. Never log it, never commit it, never paste it into a public issue.
- **Public repo:** confirm no secrets ever get committed. `.env` is gitignored; `.env.example` is safe.
- **Public figures:** replying to large accounts can invite pile-ons. The `MIN_FOLLOWER_COUNT` filter is a floor, not a ceiling — consider adding a maximum for V2.

---

## 16. DEFINITION OF DONE (for this bot's V1 go-live)

- [ ] Repo name decided (or explicitly kept)
- [ ] `GETXAPI_KEY` in `.env` and GitHub secrets
- [ ] `X_AUTH_TOKEN` in `.env` and GitHub secrets
- [ ] First live `scan` reviewed; queries tuned
- [ ] At least 3 real replies approved and posted; output quality confirmed by owner
- [ ] GitHub Actions cron verified running
- [ ] Bot label added to the X account
- [ ] README/CONTRIBUTING rewritten or removed
- [ ] `LICENSE` added

---

## 17. HANDOFF PROMPT (short form — paste into a new session)

> You are resuming **Vegan Defender Bot** at `/Users/yogibairagi/Developer/vegan-defender-bot` (git repo, remote `https://github.com/Yogendra96/vegan-defender-bot.git`, branch `main`). It's a **reactive-only** X bot that replies to anti-vegan/anti-animal/anti-environment tweets with witty/socratic/fact-based responses. The full code is built and passes `ruff` + `mypy`; the knowledge base has 10 myths and 37 responses; GitHub Actions runs a scan every 4h.
>
> **Read `docs/HANDOVER.md` in full before doing anything.** Key points: (1) the blocker is credentials — `.env` has empty `GETXAPI_KEY` and `X_AUTH_TOKEN`; (2) `README.md` and `CONTRIBUTING.md` are STALE and describe a dead Twitter-API-v2 design — trust `src/` and `docs/ARCHITECTURE.md` instead; (3) never enable auto-posting until the owner reviews real replies; (4) the API provider is GetXAPI (~$0.84/mo, no URL tax) — do not switch without new pricing data.
>
> **First actions:** ask the owner (a) whether to rename the repo (candidates in §13) and (b) for the GetXAPI key and X `auth_token`; then run `uv run python run.py scan` and `uv run python run.py queue` and review candidates together.
