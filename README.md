# AI Web Testing Framework

AI-powered web UI testing with self-healing locators, automated test generation, and visual analysis.

## Quick Start

```bash
# Setup
chmod +x scripts/setup_environment.sh && ./scripts/setup_environment.sh
source venv/bin/activate

# Generate tests for any URL
python cli.py generate-ai --url https://your-app.com --description "test login and signup"

# Run tests with reports
python cli.py run --file examples/test_configs/login_tests.json --report

# Find best locators
python cli.py find-locators --url https://your-app.com --element "submit button"
```

See [DOCUMENTATION.md](DOCUMENTATION.md) for the complete guide.

## Key Features

- **AI Test Generation** — describe your app, AI writes all tests
- **Self-Healing Locators** — tests fix themselves when UI changes
- **Visual AI Analysis** — screenshots analyzed by GPT-4 Vision
- **AI Bug Reports** — root cause + fix suggestions for every failure
- **Multi-Browser** — Chromium, Firefox, WebKit
- **HTML/JSON/PDF/JUnit Reports** — for any audience or CI system

## Commands

| Command | What It Does |
|---|---|
| `python cli.py generate-ai --url URL` | Generate test cases with AI |
| `python cli.py run --file FILE` | Execute a test suite |
| `python cli.py find-locators --url URL --element DESC` | Find best CSS/XPath |
| `python cli.py analyze-visual --url URL` | AI visual inspection |
| `python cli.py heal-check` | View self-healing history |
