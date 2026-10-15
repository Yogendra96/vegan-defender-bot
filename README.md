# Vegan Defender Bot

A reactive Twitter/X bot that defends veganism, animal rights, and the environment against attacks using witty, socratic, and fact-based replies.

![Python](https://img.shields.io/badge/python-3.11+-blue)
![Package Manager](https://img.shields.io/badge/package%20manager-uv-purple)
![License](https://img.shields.io/badge/license-MIT-green)
![API Provider](https://img.shields.io/badge/API-GetXAPI-orange)

---

## Mission & Philosophy

**Mission:** Defend veganism, animal rights, and the environment by replying to attack tweets with wit, Socratic questioning, and cited facts. Persuasion via psychological jiu-jitsu, **never harassment**.

### Core Principles
1. **Reactive only:** Never posts original content, never likes, retweets, follows, or DMs. Only replies to attack tweets.
2. **Target arguments, not people:** No ad hominem attacks, insults, or harassment.
3. **Evidence-backed:** Fact responses always cite peer-reviewed or authoritative sources (FAO, WHO, PubMed, Nature, Oxford, Harvard).
4. **Low volume & high quality:** ~30–60 replies/month to ensure quality control, human oversight, and full ToS compliance.
5. **Human-in-the-loop:** `APPROVAL_MODE=manual` queues replies for review before posting.

### Four Response Archetypes

| Type | Intent | Tone |
|------|--------|------|
| `wit` | Disarm with humor | Sharp, clever, slightly absurd |
| `socratic` | Provoke reflection | A single pointed question exposing contradictions |
| `fact` | Counter with data | Statistic + reputable source link |
| `defense` | Direct rebuttal | Firm ethical and logical counterpunch |

---

## Architecture

The bot uses **GetXAPI** for pay-per-call access (~$0.84/month for ~60 replies, avoiding the official X pay-per-use $0.20 URL tax on links).

```
GetXAPI advanced_search ($0.001/call)
   │
   ▼
src/monitor.py (filters: follower count, tweet age, bot keywords)
   │
   ▼
src/engine.py (sentence-transformers cosine match against knowledge/)
   │
   ▼
SQLite queue (status = 'pending') in data/replies.db
   │
   ▼
src/approve.py (Human review via Rich CLI)
   │
   ▼
src/poster.py (POST /twitter/tweet/create via GetXAPI, $0.002/call)
   │
   ▼
SQLite replies (status = 'posted') in data/replies.db
```

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) and [docs/HANDOVER.md](docs/HANDOVER.md) for full architectural specifications.

---

## Prerequisites

- **Python 3.11+**
- **[uv](https://github.com/astral-sh/uv)** (fast Python package manager)
- **GetXAPI Account:** Sign up at [getxapi.com](https://getxapi.com) for an API key ($0.10 free credits included).
- **X Account `auth_token`:** Extracted from browser cookies for posting replies.

---

## Quick Start

### 1. Clone & Install Dependencies
```bash
git clone https://github.com/Yogendra96/vegan-defender-bot.git
cd vegan-defender-bot

# Install dependencies using uv
uv sync
```

### 2. Run Setup Verification
```bash
bash scripts/setup.sh
```
This checks dependencies, creates `.env` if missing, and validates the NLP sentence-transformer model loading.

### 3. Configure Credentials
Copy `.env.example` to `.env` if not already present, and set:
```bash
# GetXAPI API Key (from getxapi.com)
GETXAPI_KEY=your_getxapi_key_here

# X auth_token cookie (DevTools → Application → Cookies → x.com → auth_token)
X_AUTH_TOKEN=your_x_auth_token_here

# Bot settings
BOT_USERNAME=vegan_defender_bot
APPROVAL_MODE=manual
```

---

## CLI Usage

All tasks are managed via the unified CLI entry point `run.py`:

```bash
# Scan X for attack tweets matching configured triggers & queue candidates
uv run python run.py scan

# View pending queue in table format
uv run python run.py queue

# Review and approve/reject queue items interactively
uv run python run.py approve list
uv run python run.py approve <id>
uv run python run.py approve --all
uv run python run.py approve reject <id>

# Post approved replies
uv run python run.py post
```

---

## Knowledge Base

The bot matches incoming tweets against myth definitions in `knowledge/`:
- **`knowledge/myths/<key>.yaml`**: Defines myth key, title, example triggers, sources, and enabled response types.
- **`knowledge/responses/<key>.md`**: Contains response blocks categorized by `## Title`, `**Type:**`, `**Tags:**`, and response text.

### Available Myths (10 topics, 37+ responses)
1. `plants_feel_pain` — Pain receptor / plant physiology myth
2. `vegan_expensive` — Cost of plant staples vs meat
3. `protein_myth` — Protein sources and completeness
4. `environment_myth` — Land use, emissions, deforestation data
5. `b12_deficiency` — B12 origins (bacterial, supplement vs livestock feed)
6. `humans_need_meat` — Human physiology and nutritional adequacy
7. `soy_estrogen` — Phytoestrogens vs mammalian estrogens
8. `almond_milk_water` — Water footprint comparisons
9. `animal_euthanasia` — Population dynamics and domestic breeding
10. `meat_tastes_good` — Sensory pleasure vs moral weight

### Adding a New Myth
1. Add `knowledge/myths/<new_key>.yaml`:
```yaml
key: new_key
title: "Myth Title"
examples:
  - "sample attack phrase 1"
  - "sample attack phrase 2"
response_type: [wit, socratic, fact]
sources:
  - "https://doi.org/..."
enable_resp: true
```

2. Add `knowledge/responses/<new_key>.md`:
```markdown
## Response Title
**Type:** wit
**Tags:** humor, logic

Your witty counterpoint here.

## Socratic Question
**Type:** socratic
**Tags:** ethics

Your targeted question here?
```

The engine automatically discovers all YAML/Markdown pairs upon restart.

---

## Configuration Reference

| Environment Variable | Default | Description |
|----------------------|---------|-------------|
| `GETXAPI_KEY` | *(empty)* | GetXAPI Bearer authentication key |
| `X_AUTH_TOKEN` | *(empty)* | X session `auth_token` cookie for write requests |
| `BOT_USERNAME` | `vegan_defender_bot` | Bot handle for display |
| `APPROVAL_MODE` | `manual` | `manual` queues replies for review; `auto` posts immediately |
| `MAX_SCAN_COUNT` | `50` | Maximum tweets evaluated per run |
| `SCAN_INTERVAL_MINUTES` | `15` | Default polling interval |
| `REPLY_DB_PATH` | `data/replies.db` | Path to SQLite database |

---

## Automation & GitHub Actions

The repository includes `.github/workflows/bot.yml` configured to run scans every 4 hours (`0 */4 * * *`).

Set the following GitHub Secrets in your repository:
- `GETXAPI_KEY`
- `X_AUTH_TOKEN`

---

## Development & Code Quality

```bash
# Run linter
uv run ruff check src/ run.py

# Run static type checker
uv run mypy src/ run.py --ignore-missing-imports

# Run tests
uv run pytest
```

---

## License

MIT License. See [LICENSE](LICENSE) for details.