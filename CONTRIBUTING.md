# Contributing to Vegan Defender Bot

Thank you for contributing to Vegan Defender Bot! We welcome new myths, response variations, bug fixes, and feature improvements.

---

## Development Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Yogendra96/vegan-defender-bot.git
   cd vegan-defender-bot
   ```

2. **Install dependencies:**
   ```bash
   uv sync
   ```

3. **Verify local environment:**
   ```bash
   bash scripts/setup.sh
   ```

---

## Project Structure

```
vegan-defender-bot/
├── .env.example          # Environment variable template
├── CONTRIBUTING.md       # Contribution guidelines (this file)
├── LICENSE               # MIT License
├── README.md             # Project documentation
├── pyproject.toml        # uv project configuration and dependencies
├── run.py                # Unified CLI entry point (scan, queue, approve, post)
├── docs/                 # Specifications and architectural docs
│   ├── ARCHITECTURE.md
│   ├── HANDOVER.md
│   ├── RESEARCH_FINDINGS.md
│   ├── ROADMAP.md
│   └── SPEC.md
├── knowledge/            # Extensible knowledge base
│   ├── myths/            # YAML trigger definitions
│   └── responses/        # Markdown response blocks
├── src/                  # Application code
│   ├── __init__.py
│   ├── approve.py        # Interactive Rich CLI for queue review
│   ├── config.py         # App configuration & search query definitions
│   ├── db.py             # SQLite database manager (replies & queue)
│   ├── engine.py         # sentence-transformers NLP matching engine
│   ├── monitor.py        # GetXAPI tweet search & filtering
│   └── poster.py         # GetXAPI reply posting
└── tests/                # Automated test suite
```

---

## Contributing to the Knowledge Base

The knowledge base is the core of the bot's intelligence. Adding new myths or expanding responses requires adding matching pairs in `knowledge/`.

### 1. Myth YAML Specification (`knowledge/myths/<key>.yaml`)

Each myth file must have:
- `key`: Unique snake_case string (must match the filename `<key>.yaml`).
- `title`: Short human-readable title.
- `examples`: List of attack phrases/variations for semantic similarity embedding.
- `response_type`: List of allowed archetypes (subset of `[wit, socratic, fact, defense]`).
- `sources`: List of URLs to scientific papers or authoritative references.
- `enable_resp`: Boolean `true` or `false`.

**Example:**
```yaml
key: plant_agriculture_animals
title: "Crop Deaths Argument"
examples:
  - "combines kill more field mice than meat"
  - "crop harvesting kills trillions of animals"
  - "vegans kill more field animals than pasture cattle"
response_type: [wit, socratic, fact]
sources:
  - "https://doi.org/10.1007/s10806-018-9733-0"
enable_resp: true
```

### 2. Response Markdown Specification (`knowledge/responses/<key>.md`)

The filename must match `<key>.md`. Separate multiple responses using `## Title` headings:

```markdown
## Crop death mathematics
**Type:** fact
**Tags:** science, agriculture

Most harvested crops feed livestock, not humans. In fact, livestock consume 70%+ of global grain and soy. Eating plants directly requires far fewer crops harvested and far fewer field deaths.

Source: https://doi.org/10.1007/s10806-018-9733-0

## Socratic field question
**Type:** socratic
**Tags:** ethics, logic

If you genuinely care about field animals killed in crop harvesting, wouldn't you choose the diet that feeds plants directly to humans instead of cycling 10x more grain through livestock first?
```

### 3. Response Archetypes

| Type | Intent | Tone |
|------|--------|------|
| `wit` | Disarm through humor | Clever, sharp, memorable |
| `socratic` | Prompt critical thinking | A single, pointed question exposing double standards |
| `fact` | Counter with hard science | Statistics with citations from reputable peer-reviewed sources |
| `defense` | Stand firm on ethics | Direct moral and logical rebuttal |

### 4. Testing Your Addition

Verify that the NLP model correctly matches your triggers:

```bash
uv run python -c "
from src.engine import ResponseEngine
engine = ResponseEngine()
match = engine.match('combines kill millions of field mice')
print('Matched myth:', match['myth_key'], 'with confidence:', match['confidence'])
"
```

---

## Code Quality Standards

Before committing, ensure all checks pass:

```bash
# 1. Lint with ruff
uv run ruff check src/ run.py

# 2. Type-check with mypy
uv run mypy src/ run.py --ignore-missing-imports

# 3. Run unit tests
uv run pytest
```

---

## Commit Guidelines

We use [Conventional Commits](https://www.conventionalcommits.org/):
- `feat: add crop deaths myth and responses`
- `fix: handle 429 rate limit backoff in poster`
- `docs: update setup documentation`
- `test: add unit tests for db approval flow`