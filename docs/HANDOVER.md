# Vegan Defender Bot — Handover Prompt

> Copy everything below into a fresh agent session to resume this project.

---

## YOUR MISSION

You are taking over a **Twitter/X reply bot** that defends veganism, animal rights, and the environment. It monitors X for attack tweets, matches them against a knowledge base, generates a witty/socratic/fact-based reply, and (after manual approval) posts the reply.

**Core constraint: the bot is REACTIVE ONLY.** It never posts proactively, never follows/likes/retweets, and never initiates. It only replies to tweets that attack veganism, animal welfare, or environmental positions. Tone is sharp but never harassing — psychological jiu-jitsu, not abuse.

---

## REPO & ENVIRONMENT FACTS

| Fact | Value |
|------|-------|
| Project path (local) | `/Users/yogibairagi/Developer/vegan-defender-bot` |
| Git remote | `https://github.com/Yogendra96/vegan-defender-bot.git` |
| Branch | `main` |
| Latest commit | `ca2eb37` — "Initial scaffold: NLP-powered vegan defender Twitter bot" |
| Working tree | Clean (staged & pushed) |
| Platform | macOS (darwin), Python 3.12 (via uv), uv 0.11.x |
| GitHub account | `Yogendra96` (gh CLI authenticated) |
| Package manager | `uv` (NOT pip/poetry) |

⚠️ **The workspace root `/Users/yogibairagi/Developer` is NOT a git repo.** The project lives in the `vegan-defender-bot/` subfolder which IS its own git repo. Always `cd` into the project dir.

---

## CURRENT STATE: WHAT'S DONE

### ✅ Completed
1. **Full Python project scaffold** — uv-managed, `pyproject.toml`, deps installed.
2. **NLP response engine** — `sentence-transformers` (`all-MiniLM-L6-v2`) semantic matching. Verified working: 10 myths load, test queries match at 0.97–1.00 confidence.
3. **Knowledge base** — 10 myth YAML files + 10 response MD files = **37 distinct responses** across `wit / socratic / fact / defense` types, with source links.
4. **Monitor** — GetXAPI `advanced_search` with 15 attack queries, filters (followers, age, retweets, bot/AI words), dedupe, queueing.
5. **Poster** — GetXAPI `tweet/create` with `reply_to_tweet_id`.
6. **SQLite layer** — `replies` history table + `queue` table with approve/reject/status.
7. **Approval CLI** — `list`, `approve <id>`, `approve --all`, `reject <id>`.
8. **GitHub Actions workflow** — `.github/workflows/bot.yml`, runs `scan` every 4h + `post` job.
9. **Setup script** — `scripts/setup.sh` (installs uv, syncs deps, verifies NLP engine).
10. **Docs** — SPEC, ARCHITECTURE, ROADMAP, RESEARCH_FINDINGS (see `docs/`).
11. **Local verification passed** — `ruff` clean, `mypy` clean, setup script runs end-to-end.

### ⏳ NOT Done (this is your job)
1. **Repo rename** — owner wants the repo renamed to something less overtly "vegan" (open decision, see below).
2. **GetXAPI signup + credentials** — `.env` currently has **empty** `GETXAPI_KEY` and `X_AUTH_TOKEN`.
3. **GitHub Actions secrets** — `GETXAPI_KEY` and `X_AUTH_TOKEN` not yet set on the repo.
4. **First live scan** — never run against the real API (no key yet).
5. **Auto-post flip** — currently `APPROVAL_MODE=manual`; leave it manual until output quality is trusted.

---

## CRITICAL PATH (next actions, in order)

1. **Rename repo** (if owner chooses). `gh repo rename <new-name>` then update local remote:
   `git remote set-url origin https://github.com/Yogendra96/<new-name>.git`
2. **GetXAPI signup** → https://getxapi.com → get API key. Add to `.env` as `GETXAPI_KEY`.
3. **Extract X `auth_token`** → log into X.com → DevTools → Application → Cookies → copy `auth_token`. Add to `.env` as `X_AUTH_TOKEN`.
4. **Add GitHub secrets**: `gh secret set GETXAPI_KEY` and `gh secret set X_AUTH_TOKEN` (run from repo dir).
5. **First live test locally**: `uv run python run.py scan` → then `uv run python run.py queue` to inspect candidates.
6. **Manually approve a few**: `uv run python run.py approve <id>` → verify posted reply looks right.
7. **Push + enable Actions** — confirm the 4-hourly cron works.
8. **(Later) auto-post** — only after confidence in output.

---

## OPEN DECISION: REPO NAME

Owner explicitly rejected `vegan-defender-bot` as "too in your face vegan." Suggested candidates (owner has not chosen):

- `leaf-counter`, `bean-counter`, `shortcut-bot`, `roots-reply`
- `counterpoint-bot`, `question-master`, `why-bot`, `think-twice`
- `canopy-bot`, `well-spring`, `green-mirror`
- `citation-bot`, `peer-bot`, `source-bot`, `margin-bot`
- `stem-bot`, `root-bot`, `oak-bot`, `true-grit`

**Ask the owner to pick before renaming.** Do not rename unprompted.

---

## ARCHITECTURE & DATA FLOW

```
GetXAPI advanced_search  ($0.001/call)
        │  ?query=...&queryType=Latest
        ▼
src/monitor.py  →  filters  →  src/engine.py (sentence-transformers match)
        │                              │
        │                              ▼
        │                     myth YAML + response MD
        ▼
src/db.py  →  queue table (status=pending)
        ▼
src/approve.py  →  human reviews (CLI)
        ▼
src/poster.py  →  GetXAPI tweet/create ($0.002/call, no URL tax)
        ▼
src/db.py  →  replies table (status=posted)
```

### API provider decision (already researched — do NOT re-litigate unless costs changed)
- **Official X API free tier is DEAD** (removed Feb 2026). Pay-per-use has a **$0.20/post URL tax** — kills fact replies with source links.
- **TweetAPI** = $17/mo flat — overkill.
- **GetXAPI** ✅ chosen: $0.001/search, $0.002/reply, no URL tax, $0.10 free credits, no subscription. **~$0.84/month** at expected volume (720 reads + 60 writes).
- **Bluesky AT Protocol** = free fallback, but smaller audience, weaker search. Documented in `docs/ARCHITECTURE.md`. Not implemented.

---

## FILE MAP (what each file does)

| Path | Purpose |
|------|---------|
| `run.py` | CLI entry: `scan` / `post` / `queue` / `approve` |
| `src/config.py` | Env loading, GetXAPI endpoints, **15 attack queries**, filter constants, model name |
| `src/engine.py` | Loads YAML+MD knowledge, builds embeddings, cosine-sim match, picks a response by type |
| `src/monitor.py` | Calls GetXAPI search, applies filters, queues candidates |
| `src/poster.py` | Posts replies via GetXAPI, marks DB status |
| `src/db.py` | SQLite `replies` + `queue` tables; `ReplyDatabase` and `JsonQueue` classes |
| `src/approve.py` | Rich-based CLI: list / approve / reject / approve --all |
| `src/__main__.py` | Delegates to approve CLI |
| `knowledge/myths/*.yaml` | 10 myth definitions: `key`, `title`, `examples` (triggers), `response_type`, `sources`, `enable_resp` |
| `knowledge/responses/*.md` | 37 responses, each block: `## Title`, `**Type:**`, `**Tags:**`, body text (with source URLs) |
| `scripts/setup.sh` | One-shot local setup + NLP verification |
| `.github/workflows/bot.yml` | Cron every 4h: `scan` job → artifact → `post` job |
| `docs/SPEC.md` | Full specification, API comparison, triggers |
| `docs/ARCHITECTURE.md` | Technical architecture + GetXAPI flow |
| `docs/ROADMAP.md` | Phased 6-week plan |
| `docs/RESEARCH_FINDINGS.md` | Verified API/cost research |

---

## KNOWLEDGE BASE FORMAT (to add new myths/responses)

Create a matched pair: `knowledge/myths/<key>.yaml` + `knowledge/responses/<key>.md` (`<key>` must match).

```yaml
# knowledge/myths/my_new_myth.yaml
key: my_new_myth
title: "Short Human Title"
examples:
  - "trigger phrase one"
  - "trigger phrase two"
response_type: [wit, socratic, fact, defense]   # any subset
sources:
  - "https://source-url"
enable_resp: true
```

```markdown
<!-- knowledge/responses/my_new_myth.md -->
## Response block title
**Type:** wit
**Tags:** funny, logic

The response body. Keep each under 280 chars if it must fit a single tweet.
Source links go inline as https://...
```

The engine auto-discovers new files — no code changes needed. Matching threshold is `0.3` (in `src/engine.py::match`).

---

## ENV VARS (`.env`)

```
GETXAPI_KEY=          # ← EMPTY, NEEDS VALUE (from getxapi.com)
X_AUTH_TOKEN=         # ← EMPTY, NEEDS VALUE (browser cookie)
BOT_USERNAME=vegan_defender_bot
APPROVAL_MODE=manual  # keep manual until trusted
MAX_SCAN_COUNT=50
SCAN_INTERVAL_MINUTES=15
REPLY_DB_PATH=data/replies.db
QUEUE_PATH=data/queue.json
```

`.env` is gitignored. `.env.example` is the safe template.

---

## COMMANDS CHEAT SHEET

```bash
cd /Users/yogibairagi/Developer/vegan-defender-bot

uv sync                              # install deps
bash scripts/setup.sh                # full setup + NLP verify
uv run python run.py scan            # find attack tweets → queue
uv run python run.py queue           # show pending candidates
uv run python run.py approve <id>    # approve + post one
uv run python run.py approve --all   # approve + post everything
uv run python run.py post            # post all approved
uv run ruff check src/ run.py        # lint
uv run mypy src/ run.py --ignore-missing-imports   # typecheck
```

---

## KNOWN GOTCHAS / WARNINGS

1. **Never commit `.env`** — it holds the API key and X auth token. Confirm `.gitignore` still lists it.
2. **`X_AUTH_TOKEN` is a session credential.** It expires eventually and must be re-extracted from the browser. If writes start failing with auth errors, that's the cause.
3. **macOS `.DS_Store` files** keep reappearing (already gitignored). Harmless; delete opportunistically.
4. **`src/vegan_defender_bot.egg-info/`** is generated by the editable install; gitignored, don't commit.
5. **First NLP run downloads the model** (~90MB, cached in `~/.cache/huggingface`). CI caches it; local runs are slow only once.
6. **Do NOT post with `auth_token` + link on Official X API** — that path costs $0.20/post. We use GetXAPI specifically to avoid the URL tax.
7. **Detection quality is unproven against live data.** The 15 queries in `config.py` are a first guess. After the first live scan, review how many false positives appear and tune queries + the `0.3` match threshold.
8. **Rate/abuse caution:** volume is deliberately low (≤60 replies/mo). Do not raise it aggressively or X may flag the account.
9. **Bot labeling:** X requires bot accounts to disclose automation. That has NOT been handled yet — raise with the owner before long-term use.

---

## RECOMMENDED FIRST MOVE

```
1. Ask owner: pick the new repo name (or keep current).
2. Ask owner for GETXAPI_KEY and X_AUTH_TOKEN (or have them paste into .env directly).
3. Run: uv run python run.py scan
4. Run: uv run python run.py queue   → review candidates together.
5. Tune src/config.py ATTACK_QUERIES if false positives are high.
```

Do not enable auto-posting until the owner has reviewed at least one batch of real replies.
