#!/usr/bin/env bash
set -euo pipefail

echo "=== Vegan Defender Bot — Setup ==="
echo ""

# 1. Install uv if not present
if ! command -v uv &>/dev/null; then
    echo "Installing uv..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
else
    echo "✓ uv already installed ($(uv --version))"
fi

# 2. Install dependencies
echo "Installing Python dependencies..."
uv sync
echo "✓ Dependencies installed"

# 3. Check .env
if [ ! -f .env ]; then
    cp .env.example .env
    echo ""
    echo "⚠️  Created .env from .env.example"
    echo "   You MUST fill in your GetXAPI API key and X auth_token before running."
else
    echo "✓ .env exists"
fi

# 4. Verify NLP model loads
echo ""
echo "Verifying NLP model (first download may take a moment)..."
uv run python -c "
from src.engine import ResponseEngine
engine = ResponseEngine()
print(f'✓ NLP engine loaded {len(engine.myths)} myths')
for t in ['plants feel pain', 'vegan expensive', 'where do you get protein']:
    m = engine.match(t)
    if m:
        print(f'  ✓ \"{t}\" → {m[\"myth_key\"]} ({m[\"confidence\"]:.2f})')
"

echo ""
echo "=== Setup complete! ==="
echo ""
echo "Next steps:"
echo "  1. Sign up at https://getxapi.com → get your API key"
echo "  2. Add GETXAPI_KEY and X_AUTH_TOKEN to .env"
echo "  3. Run 'uv run python run.py scan' to test"
echo "  4. Run 'uv run python run.py queue' to see candidates"
