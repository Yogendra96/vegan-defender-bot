# Contributing to Vegan Defender Bot

Thanks for helping defend veganism, animal rights, and the environment!

## Quick Start

```bash
# Clone the project
git clone https://github.com/your-repo/vegan-defender-bot.git
cd vegan-defender-bot

# Set up Python environment
uv venv
source .venv/bin/activate
uv pip install -e .

# Copy and configure environment
cp .env.example .env
# Edit .env with your Twitter API keys

# Run the bot
python -m vegan_defender_bot.monitor
```

## Knowledge Base Structure

The knowledge base is in `knowledge/` with two subdirectories:

```
knowledge/
├── myths/           # Trigger definitions (YAML)
│   └── <myth_name>.yaml
└── responses/      # Response text (Markdown)
    └── <myth_name>.md
```

## Adding a New Myth

### Step 1: Create the Myth YAML

Create `knowledge/myths/<myth_name>.yaml`:

```yaml
key: plants_feel_pain
title: "Plants Feel Pain"
description: "Myth that plants Feel pain like animals"
examples:
  - "plants feel pain"
  - "plants have feelings"
  - "killing plants is the same as killing animals"
response_types: [fact, socratic]
sources:
  - "https://peerj.com/articles-11102/"
enable: true
```

### Step 2: Create the Response Markdown

Create `knowledge/responses/<myth_name>.md`:

```markdown
---
response_type: fact
---
Plants lack nervous systems and brains—scientific consensus (PeerJ, 2019).

---
response_type: socratic
---
If plants felt pain, would farmers avoid harvesting crops?
```

### Step 3: Test Your Addition

```bash
python -m vegan_defender_bot.engine --test "plants feel pain"
```

## Response Format

### Frontmatter (Required)

Each response file starts with YAML frontmatter:

```yaml
---
response_type: witty  # or: fact, socratic, defense
---
```

### Response Types

| Type | Tone | When to Use |
|------|------|-------------|
| witty | Sharp, clever | General teasing |
| socratic | Question-based | Get them to think |
| fact | Source-backed | Debunking with data |
| defense | Direct counter | Strong counterarguments |

### Multiple Responses

Separate responses with `---`:

```markdown
---
response_type: witty
---
First witty response here.

---
response_type: witty
---
Second option for variety.
```

The bot randomly selects one when multiple match the response type.

## Frontmatter Fields

| Field | Required | Description |
|-------|----------|-------------|
| response_type | Yes | One of: witty, socratic, fact, defense |
| full_comment | No | Use full text vs first sentence only |
| tags | No | Additional matching tags |

## Coding Guidelines

### Python Style

- Use `ruff` for linting: `ruff check .`
- Use `pyright` for type checking: `pyright .`
- Run both before submitting PR

### Testing

```bash
# Run tests
pytest tests/

# Run with coverage
pytest --cov=vegan_defender_bot tests/
```

### Commit Messages

Follow [Conventional Commits](https://conventionalcommits.org):

```
feat: add new myth about protein
fix: handle rate limit errors in poster
docs: update README with new setup steps
```

## Getting Help

- Open an issue: https://github.com/your-repo/vegan-defender-bot/issues
- Join discussions: #vegan-defender-bot on Discord

## Attribution

Contributors are credited in README.md and on the project site.