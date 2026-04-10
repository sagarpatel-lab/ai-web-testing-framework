#!/usr/bin/env bash
# Run the framework's own unit tests with coverage

set -e
source venv/bin/activate 2>/dev/null || true

echo "Running AI Web Testing Framework unit tests..."
python -m pytest tests/ \
    -v \
    --tb=short \
    --no-header \
    -q

echo ""
echo "Done."
