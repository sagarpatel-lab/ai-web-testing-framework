#!/usr/bin/env bash
# Generate AI test cases for a target URL
# Usage: ./scripts/generate_tests.sh https://example.com "test login and signup"

set -e
source venv/bin/activate 2>/dev/null || true

URL="${1:-https://the-internet.herokuapp.com}"
DESCRIPTION="${2:-Test all main UI functionality}"

echo "Generating tests for: $URL"
echo "Description: $DESCRIPTION"
echo ""

python cli.py generate-ai \
    --url "$URL" \
    --description "$DESCRIPTION" \
    --types smoke \
    --types functional \
    --types negative \
    --count 10

echo ""
echo "Tests generated! Check the examples/ directory."
