# AI Web Testing Framework — Complete Documentation

**Version:** 1.0.0 | **Language:** Python 3.8+ | **Engine:** Playwright + AI

---

## Table of Contents

1. [What Is This Framework?](#1-what-is-this-framework)
2. [What Problems Does It Solve?](#2-what-problems-does-it-solve)
3. [Architecture & System Design](#3-architecture--system-design)
4. [Complete Flow — How Everything Works](#4-complete-flow--how-everything-works)
5. [Project Structure Explained](#5-project-structure-explained)
6. [Installation — Step by Step](#6-installation--step-by-step)
7. [Configuration Guide](#7-configuration-guide)
8. [Usage Guide — All Commands](#8-usage-guide--all-commands)
   - [8.1 Generate AI Tests](#81-generate-ai-tests)
   - [8.2 Run Tests](#82-run-tests)
   - [8.3 Find Locators with AI](#83-find-locators-with-ai)
   - [8.4 Visual UI Analysis](#84-visual-ui-analysis)
   - [8.5 Self-Healing History](#85-self-healing-history)
9. [Writing Test Files](#9-writing-test-files)
10. [Page Object Pattern](#10-page-object-pattern)
11. [AI Features In Depth](#11-ai-features-in-depth)
    - [11.1 AI Test Generation](#111-ai-test-generation)
    - [11.2 AI Locator Finder](#112-ai-locator-finder)
    - [11.3 Self-Healing Locators](#113-self-healing-locators)
    - [11.4 AI Bug Analysis](#114-ai-bug-analysis)
    - [11.5 Visual AI Analysis](#115-visual-ai-analysis)
12. [Understanding Reports](#12-understanding-reports)
13. [CI/CD Integration](#13-cicd-integration)
14. [Core API Reference](#14-core-api-reference)
15. [Error Reference](#15-error-reference)
16. [Best Practices](#16-best-practices)
17. [Frequently Asked Questions](#17-frequently-asked-questions)

---

## 1. What Is This Framework?

The **AI Web Testing Framework** is a professional-grade Python library that automates testing of **real web applications** — including all UI interactions, navigation flows, form handling, visual validation, and accessibility checks.

### Key Capabilities

| Capability | Description |
|---|---|
| **AI Test Generation** | Describe your app in plain English — AI writes all test cases |
| **AI Locator Finding** | AI analyzes the DOM and generates the most stable CSS/XPath selectors |
| **Self-Healing Locators** | When elements change/move, AI automatically finds them again |
| **Visual AI Analysis** | GPT-4 Vision scans screenshots for UI bugs and visual regressions |
| **AI Bug Reports** | Every failure gets a detailed root cause analysis and fix suggestions |
| **Multi-Browser** | Chromium, Firefox, and WebKit (Safari engine) |
| **Page Object Pattern** | `BasePage` class with 40+ built-in actions for clean, reusable tests |
| **Professional Reports** | HTML, JSON, PDF, and JUnit XML for every audience |
| **Zero Setup AI** | AI features are optional — all testing works without any API key |

---

## 2. What Problems Does It Solve?

| Traditional Pain | How This Framework Solves It |
|---|---|
| Writing test cases from scratch takes days | AI generates them in minutes from a URL |
| Locators break every time the UI changes | Self-healing finds the element automatically |
| Tests fail and you don't know why | AI explains root cause and exact fix in plain English |
| Hard to know which selector to use | AI finds and ranks the 5 most stable locators |
| Screenshots don't tell you what's wrong | AI vision reads the screenshot and describes the issue |
| Waiting for elements causes flakiness | Smart waits based on network state and element state |
| Different tools for different test types | One framework covers UI, visual, accessibility, negative tests |

---

## 3. Architecture & System Design

```
┌──────────────────────────────────────────────────────────────────────┐
│                         ENTRY POINTS                                 │
│                                                                      │
│   cli.py (CLI)            examples/ (pytest)        REST API*        │
└────────────────┬──────────────────┬───────────────────────┬──────────┘
                 │                  │                       │
                 ▼                  ▼                       ▼
┌──────────────────────────────────────────────────────────────────────┐
│                           AI LAYER                                   │
│                                                                      │
│  ┌─────────────────┐  ┌──────────────────┐  ┌───────────────────┐   │
│  │  LLMManager     │  │  TestGenerator   │  │  LocatorFinder    │   │
│  │                 │  │                  │  │                   │   │
│  │ OpenAI          │  │ URL → TestSuite  │  │ Description →     │   │
│  │ Anthropic       │  │ Screenshot →     │  │ CSS/XPath ranked  │   │
│  │ Google Gemini   │  │ TestSuite        │  │ by stability      │   │
│  │                 │  │                  │  │                   │   │
│  │ Auto fallback   │  │ JSON + .py file  │  │ Validates live    │   │
│  └────────┬────────┘  └──────────────────┘  └───────────────────┘   │
│           │                                                          │
│  ┌────────▼────────┐  ┌──────────────────┐  ┌───────────────────┐   │
│  │  SelfHealer     │  │  BugAnalyzer     │  │  VisualAnalyzer   │   │
│  │                 │  │                  │  │                   │   │
│  │ 1. Check cache  │  │ Error → severity │  │ Screenshot →      │   │
│  │ 2. Fuzzy DOM    │  │ Root cause AI    │  │ Issues list       │   │
│  │ 3. AI heal      │  │ Fix suggestions  │  │ Regression diff   │   │
│  │ 4. Persist fix  │  │ Jira/GitHub fmt  │  │ AI commentary     │   │
│  └─────────────────┘  └──────────────────┘  └───────────────────┘   │
└──────────────────────────────────────────────────────────────────────┘
                 │
                 ▼
┌──────────────────────────────────────────────────────────────────────┐
│                           CORE ENGINE                                │
│                                                                      │
│  ┌─────────────────┐  ┌──────────────────┐  ┌───────────────────┐   │
│  │  BrowserManager │  │  BasePage        │  │  ElementFinder    │   │
│  │                 │  │                  │  │                   │   │
│  │ Playwright      │  │ 40+ actions:     │  │ Strategies:       │   │
│  │ Chromium /      │  │ click, fill,     │  │ data-testid       │   │
│  │ Firefox /       │  │ select, hover,   │  │ aria-label        │   │
│  │ WebKit          │  │ drag, upload,    │  │ role-based        │   │
│  │                 │  │ assert_*, etc.   │  │ css / xpath       │   │
│  │ Context pool    │  │                  │  │ text content      │   │
│  └─────────────────┘  └──────────────────┘  └───────────────────┘   │
│                                                                      │
│  ┌─────────────────┐  ┌──────────────────┐  ┌───────────────────┐   │
│  │  TestRunner     │  │  ScreenshotMgr   │  │  WaitStrategies   │   │
│  │                 │  │                  │  │                   │   │
│  │ Sequential or   │  │ Capture on fail  │  │ element visible   │   │
│  │ Parallel mode   │  │ Element level    │  │ network idle      │   │
│  │ Retry handling  │  │ Baseline compare │  │ URL contains      │   │
│  │ Result tracking │  │ PNG/JPEG         │  │ custom condition  │   │
│  └─────────────────┘  └──────────────────┘  └───────────────────┘   │
└──────────────────────────────────────────────────────────────────────┘
                 │
                 ▼
┌──────────────────────────────────────────────────────────────────────┐
│                         REPORTING                                    │
│                                                                      │
│   HTML Report      JSON Report       JUnit XML       Markdown Bugs   │
│   (visual table)   (CI parsing)      (Jenkins/GH)    (Jira/GitHub)   │
└──────────────────────────────────────────────────────────────────────┘
```

---

## 4. Complete Flow — How Everything Works

### Flow A — AI Test Generation (from URL)

```
Developer runs:
  python cli.py generate-ai --url https://shop.example.com -d "test checkout"
          │
          ▼
  BrowserManager launches Chromium (headless)
          │
          ▼
  Navigates to the URL
          │
          ▼
  DOMAnalyzer extracts all interactable elements:
    inputs, buttons, links, forms, labels, roles
          │
          ▼
  Prompt is built:
    [URL] + [description] + [test types] + [DOM context] + [count]
          │
          ▼
  LLMManager sends to OpenAI (or Anthropic/Google as fallback)
          │
          ▼
  AI returns JSON array of test cases:
    Each has: name, steps[], assertions[], priority, tags
          │
          ▼
  TestGenerator parses and creates TestSuite object
          │
          ▼
  Writes two files:
    examples/ai_generated_test_checkout.py  ← runnable pytest file
    examples/ai_generated_test_checkout_config.json  ← config
          │
          ▼
  Developer runs the generated tests:
    python cli.py run --file examples/ai_generated_test_checkout_config.json --report
```

### Flow B — Test Execution with Self-Healing

```
python cli.py run --file test_config.json --bug-analysis
          │
          ▼
  TestRunner.run_suite() begins
          │
          ▼
  BrowserManager.launch() → new context → new page
          │
          ▼
  For each TestCase:
    ┌─────────────────────────────────────────────────┐
    │  For each Step:                                 │
    │    ├── dispatch_action(action, locator, value)  │
    │    │                                            │
    │    │   If action succeeds → log PASS → next     │
    │    │                                            │
    │    │   If action fails:                         │
    │    │     ├── SelfHealer.heal() triggered        │
    │    │     │     1. Check healed_locators.json    │
    │    │     │     2. Fuzzy DOM match (fuzzywuzzy)  │
    │    │     │     3. AI re-identification          │
    │    │     │     4. Save to cache if successful   │
    │    │     │                                      │
    │    │     ├── If healed → retry step → PASS      │
    │    │     └── If not healed → FAIL               │
    │    │                                            │
    │  For each Assertion:                            │
    │    ├── Run assertion (visible/text/url/count)   │
    │    └── If fails → mark test FAIL                │
    └─────────────────────────────────────────────────┘
          │
          ▼  (on failure)
  ScreenshotManager.capture_on_failure()
          │
          ▼
  AIBugAnalyzer.analyze_with_screenshot()
    → GPT-4 Vision reads the failure screenshot
    → Returns: severity, root_cause, steps_to_reproduce, fix_suggestions
          │
          ▼
  SuiteResult collected
          │
          ▼
  ReportGenerator.generate_all()
    → HTML report (visual)
    → JSON report (CI)
    → JUnit XML (Jenkins/GH Actions)
          │
          ▼
  BugReporter.export_all()
    → bugs_*.json
    → bugs_*.md (Jira/GitHub ready)
```

### Flow C — Self-Healing Detail

```
  Element locator "#submit-button" fails (element renamed to "#btn-submit")
          │
          ▼
  Step 1 — Cache check:
    Look in data/healed_locators.json
    Key: "https://app.com/checkout::#submit-button"
    → Cache miss (first time seeing this failure)
          │
          ▼
  Step 2 — Fuzzy DOM Match:
    Extract all DOM elements from current page
    Query: "submit-button" (from the broken locator)
    Fuzzy match against: id, name, aria-label, text, data-testid
    Best match: <button id="btn-submit"> text="Submit Order" — score 82%
    Confidence threshold: 75% → PASS → use this locator
          │
          ▼
  Step 3 (if fuzzy fails) — AI Healing:
    Send broken locator + DOM context to AI
    AI returns: [
      { "locator": "#btn-submit", "confidence": 0.92 },
      { "locator": "button[type=submit]", "confidence": 0.78 }
    ]
    Try each in order until one validates → use it
          │
          ▼
  Save to cache:
    "https://app.com/checkout::#submit-button" → "#btn-submit"
          │
          ▼
  Test continues normally — healed_locators count += 1
  Next run → cache hit → instant healing, no AI call needed
```

---

## 5. Project Structure Explained

```
ai-web-testing-framework/
│
├── cli.py                    ← Main entry point — 5 commands
├── setup.py                  ← Python package install config
├── requirements.txt          ← All dependencies
├── pytest.ini                ← pytest configuration + custom markers
├── .env.example              ← Copy to .env and fill in your keys
│
├── config/
│   ├── settings.py           ← Pydantic settings loaded from .env
│   └── framework_config.json ← JSON defaults (overridden by .env)
│
├── core/                     ← The testing engine
│   ├── base_page.py          ← COMMON CLASS: 40+ page actions — inherit this
│   ├── browser_manager.py    ← Launch/close Chromium/Firefox/WebKit
│   ├── element_finder.py     ← Smart multi-strategy element location
│   ├── screenshot_manager.py ← Capture, store, compare screenshots
│   ├── test_runner.py        ← Execute suites, collect StepResult/TestResult
│   └── exceptions.py        ← 10 custom exception types
│
├── ai/                       ← AI integration
│   ├── llm_manager.py        ← Unified OpenAI/Anthropic/Google with fallback
│   ├── test_generator.py     ← URL → TestSuite → pytest file
│   ├── locator_finder.py     ← Description → ranked CSS/XPath suggestions
│   ├── self_healer.py        ← Broken locator → auto-healed locator + cache
│   ├── bug_analyzer.py       ← Failure → BugReport with Jira/GitHub format
│   └── visual_analyzer.py   ← Screenshot → UI issues + regression detection
│
├── reporting/
│   ├── report_generator.py   ← HTML / JSON / PDF / JUnit XML
│   └── bug_reporter.py       ← JSON + Markdown bug report export
│
├── utils/
│   ├── base_page.py          ← (see core/ — same class)
│   ├── dom_analyzer.py       ← Extract page elements as text for AI prompts
│   ├── helpers.py            ← ID gen, duration format, retry decorator
│   ├── validators.py         ← URL, locator, browser validation
│   ├── retry_handler.py      ← Exponential backoff retry with logging
│   └── wait_strategies.py   ← 8 types of smart waits
│
├── tests/                    ← Unit tests for the framework itself
│   ├── conftest.py           ← pytest fixtures: settings, browser, page
│   ├── test_helpers.py       ← Tests for utility functions
│   ├── test_exceptions.py    ← Tests for custom exceptions
│   └── test_validators.py   ← Tests for validators
│
├── examples/
│   ├── google_search_test.py ← Ready-to-run: Google search tests
│   ├── login_flow_test.py    ← Ready-to-run: Login flow tests
│   ├── e2e_checkout_test.py  ← Ready-to-run: Full checkout E2E
│   ├── page_objects/
│   │   └── login_page.py    ← Example Page Object inheriting BasePage
│   └── test_configs/
│       ├── google_tests.json ← JSON config for CLI runner
│       └── login_tests.json  ← JSON config for CLI runner
│
└── scripts/
    ├── setup_environment.sh  ← Full automated setup (run this first)
    ├── run_tests.sh          ← Run framework unit tests
    └── generate_tests.sh     ← Generate AI tests for a URL
```

---

## 6. Installation — Step by Step

### Prerequisites

- Python **3.8 or higher**
- Internet connection (to reach target applications)
- An API key from OpenAI, Anthropic, or Google *(for AI features only)*

### Step 1 — Extract and enter the project

```bash
unzip ai-web-testing-framework.zip
cd ai-web-testing-framework
```

### Step 2 — Run the automated setup

```bash
chmod +x scripts/setup_environment.sh
./scripts/setup_environment.sh
```

This script does:
- Checks Python version (must be 3.8+)
- Creates a virtual environment in `venv/`
- Installs all Python packages from `requirements.txt`
- Downloads Chromium browser via Playwright
- Creates `logs/`, `reports/`, `screenshots/`, `data/` directories
- Copies `.env.example` → `.env`

### Step 3 — Activate the virtual environment

```bash
# macOS / Linux
source venv/bin/activate

# Windows
venv\Scripts\activate
```

You should see `(venv)` in your terminal prompt. Do this every time you open a new terminal.

### Step 4 — Configure environment variables

```bash
# Open .env in any text editor
nano .env
# or
code .env
```

Fill in at least one AI key for AI features. All other settings have sensible defaults.

### Step 5 — Verify installation

```bash
python cli.py --help
```

Expected output:
```
Usage: cli.py [OPTIONS] COMMAND [ARGS]...

  AI-Powered Web Testing Framework — test any website with AI assistance.

Commands:
  generate-ai     Generate test cases for any URL using AI.
  run             Run web UI tests from a JSON config file.
  find-locators   Find stable locators for an element using AI.
  analyze-visual  Analyze a page screenshot for UI issues using AI vision.
  heal-check      Show self-healing history and statistics.
```

### Step 6 — Run your first test

```bash
python cli.py run --file examples/test_configs/google_tests.json --report
```

---

## 7. Configuration Guide

### Environment Variables (`.env`)

All variables use the `AIWT_` prefix.

#### AI Provider Keys

```env
AIWT_OPENAI_API_KEY=sk-...          # Primary AI provider
AIWT_ANTHROPIC_API_KEY=sk-ant-...   # Fallback AI provider
AIWT_GOOGLE_API_KEY=...             # Second fallback
AIWT_DEFAULT_AI_PROVIDER=openai     # Which to try first
AIWT_AI_MODEL=gpt-4o               # Text model
AIWT_AI_VISION_MODEL=gpt-4o        # Vision model (screenshots)
```

#### Browser Settings

```env
AIWT_BROWSER=chromium               # chromium | firefox | webkit
AIWT_HEADLESS=true                  # true = no visible window
AIWT_SLOW_MO=0                      # Delay between actions in ms (useful for debugging)
AIWT_VIEWPORT_WIDTH=1920
AIWT_VIEWPORT_HEIGHT=1080
AIWT_BROWSER_TIMEOUT=30000          # Page load timeout in ms
```

#### Self-Healing

```env
AIWT_SELF_HEALING=true              # Enable/disable self-healing
AIWT_HEALING_MAX_ATTEMPTS=3         # How many strategies to try
AIWT_HEALING_CONFIDENCE_THRESHOLD=0.75   # Min confidence to accept a healed locator
```

#### Test Execution

```env
AIWT_PARALLEL_WORKERS=1             # Tests to run at once (1 = sequential)
AIWT_MAX_RETRIES=2                  # Retry count on transient failures
AIWT_ELEMENT_TIMEOUT=10000          # Wait for elements (ms)
AIWT_PAGE_LOAD_TIMEOUT=30000        # Wait for page loads (ms)
AIWT_BASE_URL=https://myapp.com     # Base URL prepended to relative paths
```

#### Reporting

```env
AIWT_REPORT_DIR=./reports
AIWT_REPORT_FORMATS=html,json       # html | json | pdf | junit
AIWT_INCLUDE_SCREENSHOTS_IN_REPORT=true
AIWT_REPORT_RETENTION_DAYS=30
```

---

## 8. Usage Guide — All Commands

### 8.1 Generate AI Tests

**Basic — generate 10 tests for any URL:**

```bash
python cli.py generate-ai --url https://your-app.com
```

**With description (strongly recommended):**

```bash
python cli.py generate-ai \
  --url https://your-app.com/login \
  --description "Test that users can log in with valid credentials, see error on wrong password, and log out"
```

**Choose specific test types:**

```bash
python cli.py generate-ai \
  --url https://shop.example.com \
  --types smoke \
  --types functional \
  --types negative \
  --types accessibility \
  --count 20
```

Available types: `smoke` `functional` `negative` `accessibility` `edge_case`

**Use vision AI (analyzes screenshot):**

```bash
python cli.py generate-ai \
  --url https://your-app.com \
  --use-screenshot \
  --description "test the dashboard and charts"
```

**Output files created:**

```
examples/ai_generated_test_login.py           ← run with: pytest examples/ai_generated_test_login.py
examples/ai_generated_test_login_config.json  ← run with: python cli.py run --file ...
```

---

### 8.2 Run Tests

**Run from JSON config (recommended):**

```bash
python cli.py run --file examples/test_configs/login_tests.json
```

**Run from JSON config with reports:**

```bash
python cli.py run \
  --file examples/test_configs/login_tests.json \
  --report
```

**Quick URL health check:**

```bash
python cli.py run --url https://your-app.com
```

**Run in parallel (4 tests at once):**

```bash
python cli.py run \
  --file examples/test_configs/login_tests.json \
  --parallel \
  --concurrent 4
```

**Run with headed browser (see what's happening):**

```bash
python cli.py run \
  --file examples/test_configs/login_tests.json \
  --headed
```

**Run with Firefox:**

```bash
python cli.py run \
  --file examples/test_configs/login_tests.json \
  --browser firefox
```

**Full production run (all features enabled):**

```bash
python cli.py run \
  --file examples/test_configs/login_tests.json \
  --report \
  --bug-analysis \
  --parallel \
  --concurrent 3
```

**Run pytest tests directly:**

```bash
# Run a specific example
pytest examples/login_flow_test.py -v

# Run by marker
pytest examples/ -m smoke -v

# Run all examples
pytest examples/ -v --html=reports/pytest_report.html

# Run framework unit tests
pytest tests/ -v
```

---

### 8.3 Find Locators with AI

AI analyzes the live page and generates the most stable locators.

**Find locators (list all suggestions):**

```bash
python cli.py find-locators \
  --url https://your-app.com/login \
  --element "username input field"
```

Output:
```
Locator Suggestions for: 'username input field'
┌────────────┬──────────────┬──────────────────────────┬────────────────────────────┐
│ Confidence │ Strategy     │ Locator                  │ Reasoning                  │
├────────────┼──────────────┼──────────────────────────┼────────────────────────────┤
│ 95%        │ data-testid  │ [data-testid='username'] │ Stable test attribute       │
│ 88%        │ aria-label   │ [aria-label='Username']  │ Accessible and stable      │
│ 80%        │ css          │ #username                │ Unique ID                  │
│ 72%        │ css          │ input[name='username']   │ Name attribute, stable     │
│ 55%        │ xpath        │ //input[@id='username']  │ Verbose but works          │
└────────────┴──────────────┴──────────────────────────┴────────────────────────────┘
```

**Find and validate against live page:**

```bash
python cli.py find-locators \
  --url https://your-app.com/login \
  --element "login submit button" \
  --validate
```

Output:
```
Best Locator Found
  [data-testid='login-btn']
  Strategy: data-testid
  Confidence: 95%
  Reason: Most stable attribute — survives CSS changes
```

---

### 8.4 Visual UI Analysis

AI reads the screenshot and finds UI problems, bugs, and regressions.

**Analyze a page for UI issues:**

```bash
python cli.py analyze-visual \
  --url https://your-app.com \
  --context "Check the homepage for visual bugs"
```

Output shows:
- Overall quality score (0–100%)
- List of found issues with severity, location, and fix suggestion
- General recommendations

**Compare against baseline (regression detection):**

```bash
# First run creates the baseline automatically
python cli.py analyze-visual --url https://your-app.com

# Subsequent runs compare against the baseline
python cli.py analyze-visual \
  --url https://your-app.com \
  --baseline screenshots/baseline/homepage_baseline.png
```

---

### 8.5 Self-Healing History

```bash
python cli.py heal-check
```

Shows a table of all previously healed locators — what broke, what fixed it, and how many times.

---

## 9. Writing Test Files

Test files are JSON documents that the CLI can run directly.

### Full Schema

```json
{
  "id": "suite-001",
  "name": "My Application Test Suite",
  "url": "https://your-app.com",
  "description": "What this suite covers",

  "tests": [
    {
      "id": "tc-001",
      "name": "User Can Log In",
      "description": "Successful login with valid credentials",
      "priority": "high",
      "tags": ["smoke", "functional"],
      "url": "https://your-app.com/login",

      "steps": [
        {
          "action": "navigate",
          "locator": "https://your-app.com/login",
          "description": "Navigate to login page"
        },
        {
          "action": "fill",
          "locator": "#username",
          "value": "myuser@example.com",
          "description": "Enter username"
        },
        {
          "action": "fill",
          "locator": "#password",
          "value": "mypassword",
          "description": "Enter password"
        },
        {
          "action": "click",
          "locator": "button[type='submit']",
          "description": "Click login button"
        },
        {
          "action": "wait",
          "description": "Wait for redirect"
        }
      ],

      "assertions": [
        {
          "type": "url",
          "expected": "dashboard",
          "description": "URL changes to dashboard"
        },
        {
          "type": "visible",
          "locator": ".welcome-message",
          "description": "Welcome message is shown"
        }
      ]
    }
  ]
}
```

### All Available Step Actions

| Action | Required Fields | What It Does |
|---|---|---|
| `navigate` | `locator` (URL) | Go to a URL |
| `click` | `locator` | Click an element |
| `fill` | `locator`, `value` | Fill an input (instant) |
| `type` | `locator`, `value` | Type keystroke by keystroke |
| `select` | `locator`, `value` | Select a dropdown option |
| `hover` | `locator` | Move mouse over element |
| `scroll` | `locator` | Scroll element into view |
| `press_key` | `value` | Press a keyboard key |
| `wait` | — | Wait for network idle |
| `assert_visible` | `locator` | Assert element is visible |
| `assert_text` | `locator`, `value` | Assert element contains text |
| `assert_url` | `value` | Assert URL contains fragment |
| `assert_title` | `value` | Assert page title contains text |

### All Available Assertion Types

| Type | Required Fields | What It Checks |
|---|---|---|
| `visible` | `locator` | Element is visible |
| `text` | `locator`, `expected` | Element contains text |
| `url` | `expected` | Current URL contains value |
| `title` | `expected` | Page title contains value |
| `count` | `locator`, `expected` | N elements match selector |
| `enabled` | `locator` | Element is not disabled |
| `checked` | `locator` | Checkbox is checked |

---

## 10. Page Object Pattern

For complex, real applications, use the **Page Object Pattern** — each page of your app gets its own Python class that inherits `BasePage`.

### Creating a Page Object

```python
from playwright.async_api import Page
from config.settings import Settings
from core.base_page import BasePage


class CheckoutPage(BasePage):

    # ── Locators (define all selectors here — easy to update) ──
    CART_ICON = ".cart-icon"
    CHECKOUT_BUTTON = "#checkout-btn"
    FIRST_NAME = "#first-name"
    LAST_NAME = "#last-name"
    CARD_NUMBER = "#card-number"
    EXPIRY = "#expiry"
    PLACE_ORDER_BUTTON = "button[data-testid='place-order']"
    ORDER_CONFIRMATION = ".order-confirmed"

    def __init__(self, page: Page, settings: Settings) -> None:
        super().__init__(page, settings)

    # ── Page actions ────────────────────────────────────────────
    async def go_to_checkout(self) -> None:
        """Click the cart icon and then the checkout button."""
        await self.click(self.CART_ICON)
        await self.click(self.CHECKOUT_BUTTON)
        await self.waits.for_url("checkout")

    async def fill_shipping(self, first: str, last: str) -> None:
        """Fill the shipping name fields."""
        await self.fill(self.FIRST_NAME, first)
        await self.fill(self.LAST_NAME, last)

    async def fill_payment(self, card: str, expiry: str) -> None:
        """Fill the payment card fields."""
        await self.fill(self.CARD_NUMBER, card)
        await self.fill(self.EXPIRY, expiry)

    async def place_order(self) -> None:
        """Submit the order."""
        await self.click(self.PLACE_ORDER_BUTTON)
        await self.waits.for_network_idle()

    async def is_order_confirmed(self) -> bool:
        """Return True if the order confirmation message is visible."""
        return await self.finder.is_visible(self.ORDER_CONFIRMATION)
```

### Using the Page Object in a Test

```python
import pytest
from playwright.async_api import Page
from config.settings import get_settings
from examples.page_objects.checkout_page import CheckoutPage


@pytest.mark.asyncio
async def test_full_checkout(page: Page) -> None:
    settings = get_settings()
    checkout = CheckoutPage(page, settings)

    await checkout.navigate("https://myshop.com")
    await checkout.go_to_checkout()
    await checkout.fill_shipping("John", "Doe")
    await checkout.fill_payment("4111111111111111", "12/26")
    await checkout.place_order()

    assert await checkout.is_order_confirmed()
```

### BasePage — Complete Method Reference

The `BasePage` class is the **common class** for all page objects. It provides:

**Navigation**
- `navigate(url)` — Go to URL, wait for load
- `reload()` — Refresh the page
- `go_back()` — Browser back button
- `url` — Current URL property
- `get_title()` — Current page title

**Element Actions**
- `click(locator, force=False, double_click=False)` — Click
- `fill(locator, value)` — Fill input instantly
- `type(locator, text, delay=0)` — Type keystroke by keystroke
- `select_option(locator, value)` — Select dropdown
- `check(locator)` / `uncheck(locator)` — Checkbox
- `hover(locator)` — Mouse hover
- `drag_and_drop(source, target)` — Drag and drop
- `upload_file(locator, path)` — File upload
- `press_key(key)` — Keyboard press
- `scroll_to(locator)` / `scroll_to_bottom()` — Scroll

**Reading Values**
- `get_text(locator)` — Element text content
- `get_value(locator)` — Input value
- `get_attribute(locator, attr)` — HTML attribute
- `get_all_text(locator)` — All matching elements' text
- `count_elements(locator)` — Number of matches

**Assertions**
- `assert_visible(locator)` — Must be visible
- `assert_not_visible(locator)` — Must not be visible
- `assert_text(locator, expected, exact=False)` — Text match
- `assert_url_contains(fragment)` — URL check
- `assert_title(expected)` — Title check
- `assert_checked(locator)` — Checkbox state
- `assert_enabled(locator)` — Not disabled
- `assert_count(locator, count)` — Element count

**Browser Control**
- `execute_script(script)` — Run JavaScript
- `wait_for_ajax()` — Wait for network idle
- `accept_dialog()` / `dismiss_dialog()` — Alert handling

---

## 11. AI Features In Depth

### 11.1 AI Test Generation

**How it works:**
1. Framework navigates to the target URL and extracts the DOM
2. Builds a structured prompt with: URL, description, test types, element list
3. Sends to AI (OpenAI → Anthropic → Google as fallback)
4. AI returns a JSON array of test cases
5. Framework writes a runnable `.py` pytest file + a `.json` config

**What makes the AI good at this:**
- It sees the actual DOM elements on your page (ids, aria-labels, text, roles)
- It follows Playwright best practices (prefer data-testid > aria > css > xpath)
- It generates realistic user flows, not just mechanical clicks
- It creates negative tests (wrong input, edge cases) automatically

**Prompting tips for better results:**
```bash
# Bad — too vague
python cli.py generate-ai --url https://myapp.com

# Good — specific description
python cli.py generate-ai \
  --url https://myapp.com/dashboard \
  --description "Test that users can create a new project, add team members, and export to PDF"
```

### 11.2 AI Locator Finder

**Locator quality ranking (best to worst):**

```
1. data-testid="..."    → Best — purpose-built for testing, never changes
2. aria-label="..."     → Great — accessibility attribute, semantically meaningful
3. role=button[name=]   → Great — ARIA role + name combination
4. #unique-id           → Good — as long as IDs are truly unique
5. [name="field-name"]  → Good — especially for form inputs
6. .specific-class      → OK — avoid utility/styling classes
7. text=Submit          → OK — breaks if text changes
8. nth-child / position → Bad — breaks on reorder
```

### 11.3 Self-Healing Locators

Self-healing uses a **three-tier strategy**:

| Tier | Method | Speed | Cost |
|---|---|---|---|
| 1 | Cache lookup (`healed_locators.json`) | Instant | Free |
| 2 | Fuzzy DOM matching (fuzzywuzzy) | ~100ms | Free |
| 3 | AI semantic analysis | ~2–5s | API call |

**Configure healing behavior in `.env`:**

```env
AIWT_SELF_HEALING=true
AIWT_HEALING_MAX_ATTEMPTS=3       # Try up to 3 alternative strategies
AIWT_HEALING_CONFIDENCE_THRESHOLD=0.75   # Reject matches below 75% confidence
```

**Disable for specific runs (e.g., to find real regressions):**

```bash
python cli.py run --file tests.json --no-heal
```

### 11.4 AI Bug Analysis

When a test fails, `AIBugAnalyzer` creates a structured report:

| Field | Example Value |
|---|---|
| `severity` | `critical` — blocks the login flow |
| `category` | `element_not_found` |
| `title` | "Submit button not found on login page" |
| `root_cause` | "The button's data-testid was changed from 'submit-btn' to 'login-btn'" |
| `steps_to_reproduce` | Step-by-step list |
| `fix_suggestions` | "Update locator to [data-testid='login-btn']" |

The report can be exported as:
- **Jira description** (markdown table format)
- **GitHub issue** (full markdown with headers)

### 11.5 Visual AI Analysis

Uses **GPT-4 Vision** to read screenshots and identify:

- Layout/alignment problems
- Text readability and contrast issues
- Broken images or icons
- Overlapping elements
- Accessibility violations
- Error states or incomplete loading
- Missing navigation elements
- Visual differences from baseline

---

## 12. Understanding Reports

### HTML Report

Open the `.html` file in any browser. Contains:
- **Summary cards**: Total, Passed, Failed, Pass Rate with color coding
- **Results table**: Row-per-test with status, duration, URL, error details
- **Bug report section**: Each failed test's full AI analysis
- **Screenshot links**: Click to view failure screenshots

File location: `reports/report_<suite>_<id>_<timestamp>.html`

### JSON Report

```json
{
  "run_id": "run_a1b2c3d4",
  "suite_name": "Login Flow Test Suite",
  "total": 6,
  "passed": 5,
  "failed": 1,
  "pass_rate": 83.33,
  "duration_ms": 12400,
  "results": [
    {
      "test_name": "Successful Login",
      "passed": true,
      "duration_ms": 2340,
      "healed_locators": 0
    },
    {
      "test_name": "Logout After Login",
      "passed": false,
      "error": "Element not found: a[href='/logout']",
      "screenshot_path": "screenshots/logout_FAILURE_20240101.png"
    }
  ],
  "bug_reports": [...]
}
```

### JUnit XML

Compatible with **every CI/CD system** — Jenkins, GitHub Actions, GitLab CI, Azure DevOps, TeamCity, CircleCI.

```xml
<?xml version='1.0' encoding='utf-8'?>
<testsuites>
  <testsuite name="Login Flow Test Suite" tests="6" failures="1" errors="0" time="12.4">
    <testcase name="Successful Login" classname="Login Flow Test Suite" time="2.34" />
    <testcase name="Logout After Login" classname="Login Flow Test Suite" time="4.12">
      <failure message="Element not found: a[href='/logout']">
        Screenshot: screenshots/logout_FAILURE.png
      </failure>
    </testcase>
  </testsuite>
</testsuites>
```

### Bug Markdown Report

```markdown
## Bug: Submit button not found on login page

| Field | Value |
|---|---|
| **Severity** | CRITICAL |
| **URL** | https://app.example.com/login |

### Root Cause
The button's data-testid was changed from 'submit-btn' to 'login-btn-submit'
in the latest UI refactor.

### Fix Suggestions
- Update locator from `[data-testid='submit-btn']` to `[data-testid='login-btn-submit']`
- Enable self-healing to prevent this in future
```

---

## 13. CI/CD Integration

### GitHub Actions

```yaml
name: Web UI Tests
on: [push, pull_request]

jobs:
  ui-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'

      - name: Install dependencies
        run: |
          cd ai-web-testing-framework
          pip install -r requirements.txt
          python -m playwright install chromium
          python -m playwright install-deps chromium

      - name: Run smoke tests
        env:
          AIWT_OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }}
          AIWT_HEADLESS: 'true'
        run: |
          cd ai-web-testing-framework
          python cli.py run \
            --file examples/test_configs/login_tests.json \
            --report \
            --bug-analysis

      - name: Upload reports
        if: always()
        uses: actions/upload-artifact@v4
        with:
          name: test-reports
          path: ai-web-testing-framework/reports/

      - name: Upload screenshots
        if: failure()
        uses: actions/upload-artifact@v4
        with:
          name: failure-screenshots
          path: ai-web-testing-framework/screenshots/

      - name: Publish JUnit results
        if: always()
        uses: dorny/test-reporter@v1
        with:
          name: UI Test Results
          path: ai-web-testing-framework/reports/junit_*.xml
          reporter: java-junit
```

### GitLab CI

```yaml
ui-tests:
  stage: test
  image: python:3.11
  before_script:
    - cd ai-web-testing-framework
    - pip install -r requirements.txt --quiet
    - python -m playwright install chromium
    - python -m playwright install-deps chromium
  script:
    - python cli.py run --file examples/test_configs/login_tests.json --report
  after_script:
    - cd ai-web-testing-framework && python cli.py heal-check
  artifacts:
    when: always
    reports:
      junit: ai-web-testing-framework/reports/junit_*.xml
    paths:
      - ai-web-testing-framework/reports/
      - ai-web-testing-framework/screenshots/
    expire_in: 7 days
  variables:
    AIWT_HEADLESS: "true"
    AIWT_OPENAI_API_KEY: $OPENAI_API_KEY
```

### Jenkins Pipeline

```groovy
pipeline {
    agent any
    environment {
        AIWT_OPENAI_API_KEY = credentials('openai-api-key')
        AIWT_HEADLESS = 'true'
    }
    stages {
        stage('Setup') {
            steps {
                dir('ai-web-testing-framework') {
                    sh 'pip install -r requirements.txt'
                    sh 'python -m playwright install chromium'
                }
            }
        }
        stage('Generate Tests') {
            steps {
                dir('ai-web-testing-framework') {
                    sh 'python cli.py generate-ai --url $APP_URL --count 20'
                }
            }
        }
        stage('Run Tests') {
            steps {
                dir('ai-web-testing-framework') {
                    sh '''python cli.py run \
                        --file examples/test_configs/login_tests.json \
                        --report --bug-analysis --parallel --concurrent 3'''
                }
            }
        }
    }
    post {
        always {
            dir('ai-web-testing-framework') {
                junit 'reports/junit_*.xml'
                publishHTML([
                    allowMissing: false,
                    alwaysLinkToLastBuild: true,
                    reportDir: 'reports',
                    reportFiles: 'report_*.html',
                    reportName: 'AI Test Report'
                ])
                archiveArtifacts artifacts: 'screenshots/**', allowEmptyArchive: true
            }
        }
    }
}
```

---

## 14. Core API Reference

### LLMManager

```python
from ai.llm_manager import LLMManager
from config.settings import get_settings

llm = LLMManager(get_settings())

# Text completion
response = await llm.complete("Describe the login form on this page")

# Vision — analyze a screenshot
response = await llm.complete_with_image(
    "What UI issues do you see?",
    "screenshots/homepage.png"
)

print(llm.usage_stats)  # {"openai": 5, "anthropic": 0, "google": 1}
```

### AITestGenerator

```python
from ai.test_generator import AITestGenerator

generator = AITestGenerator(settings, llm)

# From URL
suite = await generator.generate_from_url(
    url="https://myapp.com",
    description="Test the user registration flow",
    test_types=["smoke", "functional", "negative"],
    count=15,
)

# From screenshot
suite = await generator.generate_from_screenshot(
    url="https://myapp.com",
    screenshot_path="screenshots/page.png",
    description="Test the dashboard",
)

# Write pytest file
path = await generator.generate_pytest_file(suite)
```

### SelfHealer

```python
from ai.self_healer import SelfHealer

healer = SelfHealer(settings, llm)

# Heal a broken locator
healed_locator = await healer.heal(
    page=page,
    failed_locator="#old-submit-btn",
    element_description="login submit button",
)

# View healing history
print(healer.healing_stats)
```

### TestRunner

```python
from core.test_runner import TestRunner

runner = TestRunner(settings, healer=healer, bug_analyzer=analyzer)

# Run a suite
result = await runner.run_suite(suite, parallel=True, max_concurrent=5)

print(result.pass_rate)    # 90.0
print(result.passed)       # 9
print(result.failed)       # 1
print(result.bug_reports)  # [BugReport(...)]
```

---

## 15. Error Reference

| Exception | When It Occurs | How to Fix |
|---|---|---|
| `BrowserError` | Browser fails to launch | Check Playwright installation: `python -m playwright install` |
| `ElementNotFoundError` | Element not in DOM after all waits | Increase `AIWT_ELEMENT_TIMEOUT` or fix the locator |
| `SelfHealingFailedError` | Self-healer exhausted all strategies | Manually update the locator in your test config |
| `NavigationError` | Page returns 4xx/5xx or DNS fails | Check the target URL is accessible |
| `AssertionFailedError` | Expected value doesn't match actual | Review your assertion — what changed on the page? |
| `LocatorError` | Malformed selector string | Fix the CSS/XPath syntax |
| `VisualRegressionError` | Screenshot diff exceeds threshold | Review the baseline or raise `AIWT_VISUAL_THRESHOLD` |
| `ConfigurationError` | Missing/invalid setting in .env | Check your .env file against .env.example |
| `ScreenshotError` | Screenshot capture fails | Check `AIWT_SCREENSHOT_DIR` path exists and is writable |
| `AIProviderError` | All AI providers failed | Check API keys in .env and network connectivity |

---

## 16. Best Practices

### Locator Priority

Always prefer locators in this order — use the first that's available:

```html
1. data-testid="login-button"          → [data-testid='login-button']
2. aria-label="Submit login form"      → [aria-label='Submit login form']
3. role + name                         → page.get_by_role("button", name="Submit")
4. Unique ID                           → #login-btn
5. Name attribute                      → [name='submit']
6. Stable class                        → .submit-button (not .mt-4 or .text-blue-500)
7. Text content                        → text=Submit
```

### Self-Healing Performance

Enable self-healing for **staging/CI environments**. Disable for **production smoke tests** where failures should be real:

```bash
# CI — self-healing on
python cli.py run --file suite.json

# Production smoke — no healing, fail hard
python cli.py run --file smoke.json --no-heal
```

### Test Isolation

Every test should be **independently runnable**. Never rely on state from a previous test:

```json
{
  "steps": [
    { "action": "navigate", "locator": "https://myapp.com/login" },
    { "action": "fill", "locator": "#username", "value": "user@test.com" },
    ...
  ]
}
```

### Flakiness Prevention

Use event-based waits instead of `sleep`:

```python
# Bad
await page.wait_for_timeout(3000)

# Good
await page.wait_for_load_state("networkidle")
await expect(page.locator(".loading-spinner")).to_be_hidden()
await page.locator(".results-list").wait_for(state="visible")
```

---

## 17. Frequently Asked Questions

**Q: Do I need an AI API key?**
No. The CLI `run` command works without any API key. AI features (`generate-ai`, `find-locators`, `analyze-visual`, `--bug-analysis`) require at least one key.

---

**Q: Which AI provider is best?**
OpenAI GPT-4o gives the best results for both text and vision tasks. Anthropic Claude is an excellent fallback. Google Gemini works for text-only tasks.

---

**Q: Can I test apps that require login?**
Yes. Two approaches:

1. Include login steps at the start of each test (in `steps[]`)
2. Use `storage_state` in BrowserManager to reuse a saved login session:

```python
# Save session after login
await context.storage_state(path="auth/session.json")

# Reuse in tests
context = await browser_manager.new_context(storage_state="auth/session.json")
```

---

**Q: How do I test apps behind a VPN or firewall?**
The browser runs locally on the same machine as your tests. If your machine can reach the app, the tests can too. No special configuration needed.

---

**Q: How many tests can I run in parallel?**
Recommended: **3–5 parallel tests** for most machines. Each test runs its own browser context (isolated). Increase `AIWT_PARALLEL_WORKERS` carefully — more parallelism means more CPU and RAM usage.

---

**Q: Can I test mobile web apps?**
Yes. Playwright supports device emulation. Add viewport and user-agent in `.env`:

```env
AIWT_VIEWPORT_WIDTH=390
AIWT_VIEWPORT_HEIGHT=844
```

Or set a device preset in code using `BrowserManager.new_context()`.

---

**Q: Self-healing isn't finding my element — what do I do?**
Lower the confidence threshold temporarily to debug:

```env
AIWT_HEALING_CONFIDENCE_THRESHOLD=0.5
```

Or run with `--headed` to watch the browser and manually find the new locator, then update your test file.

---

**Q: How do I update the visual baseline?**
Delete the baseline file from `screenshots/baseline/`. The next run will create a new baseline automatically.

---

**Q: Can I use this with Selenium instead of Playwright?**
The framework is built on Playwright for speed and reliability. Playwright is recommended for all new projects. Selenium support can be added by extending `BrowserManager`.
