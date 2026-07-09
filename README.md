# Vegan Defender Bot

Automated Twitter bot that defends veganism, animal rights, and environmental causes against attacks using witty, socratic, and fact-based replies.

![Python](https://img.shields.io/badge/python-3.11+-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Twitter API](https://img.shields.io/badge/Twitter%20API-v2-orange)

## Purpose

Vegan Defender Bot detects tweets attacking veganism, animal rights, or environmental causes and replies with thoughtful, engaging responses. Bot replies **only** to attacks (never proactive), maintaining a respectful but sharp tone.

Designed to stay within Twitter API free tier limits (500 posts/month).

## Features

- **Keyword Monitoring**: Scans for anti-vegan, anti-animal-rights, and anti-environment tweets
- **NLP Matching**: Uses sentence transformers for semantic matching
- **Multiple Response Types**: Witty, socratic, factual, and defensive responses
- **Approval Queue**: Manual approval workflow (V1) for quality control
- **Rate Limiting**: Built-in rate limiting to stay within API limits
- **Knowledge Base**: Extensible YAML + Markdown knowledge base

## Prerequisites

- Python 3.11+
- [uv](https://github.com/astral-sh/uv) (package manager)
- [Twitter Developer Account](https://developer.twitter.com/en/portal/dashboard)
- Twitter API keys (OAuth 1.0a User Context)

## Quick Start

```bash
# 1. Clone and enter project
git clone https://github.com/your-repo/vegan-defender-bot.git
cd vegan-defender-bot

# 2. Set up Python environment
uv venv
source .venv/bin/activate
uv pip install -e .

# 3. Copy environment template
cp .env.example .env

# 4. Configure your keys (see Configuration below)
# Edit .env with your Twitter API credentials

# 5. Test the setup
python -m vegan_defender_bot.engine --test "vegans are annoying"
```

## Configuration

### 1. Get Twitter API Keys

1. Go to [Twitter Developer Portal](https://developer.twitter.com/en/portal/dashboard)
2. Create a new project + app
3. Generate OAuth 1.0a User Context keys:
   - API Key
   - API Secret
   - Access Token
   - Access Token Secret
4. Copy keys to `.env`

### 2. Environment Variables

```bash
# Required: OAuth 1.0a keys
TWITTER_API_KEY=your_api_key
TWITTER_API_SECRET=your_api_secret
TWITTER_ACCESS_TOKEN=your_access_token
TWITTER_ACCESS_TOKEN_SECRET=your_access_token_secret

# Required: Your bot's Twitter username
TWITTER_BOT_USERNAME=your_bot_username

# Optional: Approval mode (auto or manual)
APPROVAL_MODE=manual

# Optional: Scan settings
MAX_SCAN_COUNT=50
SCAN_INTERVAL_MINUTES=15
```

### 3. Add Bot Label (Required for Compliance)

Twitter requires bot accounts to have a display label. Add "bot" to your profile bio or use a Profile  [X bot label](https://help.twitter.com/en/using-x/advertising-policies#:~:text=Automated%20accounts%20must%20include%20a%20bot%20label).

## Usage

### Scan for Tweets

```bash
# Scan Twitter for trigger tweets
python -m vegan_defender_bot.monitor
```

### View Approval Queue

```bash
# List pending responses
python -m vegan_defender_bot.queue

# Approve all pending
python -m vegan_defender_bot.approve --all

# Approve specific tweet
python -m vegan_defender_bot.approve --id 1234567890

# Reject specific tweet
python -m vegan_defender_bot.reject --id 1234567890
```

### Test Response Engine

```bash
# Test with sample tweet text
python -m vegan_defender_bot.engine --test "vegans are so preachy"
```

### View Reply History

```bash
# View all replies
python -m vegan_defender_bot.history

# View recent replies (last 10)
python -m vegan_defender_bot.history --limit 10
```

## Project Structure

```
vegan-defender-bot/
├── .env.example          # Environment template
├── CONTRIBUTING.md      # Contributor guidelines
├── README.md             # This file
├── docs/                 # Architecture docs
│   ├── ARCHITECTURE.md
│   ├── ROADMAP.md
│   └── SPEC.md
├── knowledge/           # Knowledge base
│   ├── myths/           # Myth/trigger definitions (YAML)
│   │   └── <myth_name>.yaml
│   └── responses/      # Response text (Markdown)
│       └── <myth_name>.md
├── vegan_defender_bot/ # Python package
│   ├── __init__.py
│   ├── monitor.py      # Twitter search + filtering
│   ├── engine.py       # NLP matching + response selection
│   ├── poster.py       # Twitter API posting
│   ├── queue.py        # Approval queue management
│   ├── config.py       # Configuration loading
│   └── database.py    # SQLite reply history
└── tests/              # Test suite
```

## Knowledge Base

The bot uses a knowledge base structure adapted from AnimalSupportBot:

### Adding New Myths

1. Create `knowledge/myths/<myth_name>.yaml`:

```yaml
key: plants_feel_pain
title: "Plants Feel Pain"
examples:
  - "plants feel pain"
  - "plants have feelings"
response_types: [fact, socratic]
sources:
  - "https://peerj.com/articles-11102/"
enable: true
```

2. Create `knowledge/responses/<myth_name>.md`:

```markdown
---
response_type: fact
---
Plants lack nervous systems and brains. Scientific consensus (PeerJ, 2019).

---
response_type: socratic
---
If plants felt pain, would farmers avoid harvesting crops?
```

3. Test: `python -m vegan_defender_bot.engine --test "plants feel pain"`

See [CONTRIBUTING.md](CONTRIBUTING.md) for detailed guide.

## API Limits

| Tier | Posts/Month | Reads/Month |
|------|------------|-------------|
| Free | 500 | 100 |
| Basic | 10,000 | 100,000 |

### Staying Within Limits

- **Scan interval**: 15 minutes (4 scans/hour)
- **Max scans**: 50 tweets/run = 200/day = 6,000/month reads
- **Replies**: 1-2/day = 30-60/month (well under 500 limit)

Warning: Free tier reads limit is tight. Monitor usage in Twitter Developer Portal.

## Architecture

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│  TWITTER SEARCH │────▶│ RESPONSE ENGINE │────▶│   POST REPLY    │
│  (monitor.py)   │     │   (engine.py)    │     │   (poster.py)  │
└─────────────────┘     └─────────────────┘     └─────────────────┘
         │                        │                        │
         ▼                        ▼                        ▼
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│  triggers.yaml   │     │  knowledge/     │     │   replies.db    │
└─────────────────┘     └─────────────────┘     └─────────────────┘
```

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for detailed architecture.

## Known Limitations

- **Text-only V1**: No image/meme detection
- **English-only**: Multi-language in future
- **Free tier limits**: May need upgrade for higher volume
- **No auto-follow/like**: Focus on replies only

See [docs/ROADMAP.md](docs/ROADMAP.md) for future plans.

## Troubleshooting

### "Rate limit exceeded" errors

- Reduce `MAX_SCAN_COUNT` in `.env`
- Increase `SCAN_INTERVAL_MINUTES`

### "authentication failed" errors

- Verify API keys in `.env` are correct
- Regenerate keys in Twitter Developer Portal

### "No tweets found" during testing

- Check trigger keywords in `knowledge/myths/`
- Verify API has search/tweet permissions

### Bot not replying

- Check `.env` has `APPROVAL_MODE=manual`
- Run `python -m vegan_defender_bot.approve --all` to approve pending

## Contributing

Contributions welcome! See [CONTRIBUTING.md](CONTRIBUTING.md) for:

- Knowledge base extension guide
- Code style guidelines
- Testing requirements
- Pull request process

## License

MIT License - see [LICENSE](LICENSE) file.

## Credits

- [AnimalSupportBot](https://github.com/veganhacktivists/animalsupportbot) - Architecture inspiration
- [tweepy](https://github.com/tweepy/tweepy) - Twitter API Python wrapper
- [sentence-transformers](https://github.com/UKPLab/sentence-transformers) - NLP matching

## Disclaimer

This bot is for educational purposes. Use at your own risk. Twitter may limit or suspend accounts that post excessively or violate their terms of service. Monitor your bot regularly and adjust behavior as needed.