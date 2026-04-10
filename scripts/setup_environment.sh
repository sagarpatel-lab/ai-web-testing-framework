#!/usr/bin/env bash
# AI Web Testing Framework — Environment Setup Script
# Usage: chmod +x scripts/setup_environment.sh && ./scripts/setup_environment.sh

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

info()    { echo -e "${BLUE}[INFO]${NC}  $1"; }
success() { echo -e "${GREEN}[OK]${NC}    $1"; }
warn()    { echo -e "${YELLOW}[WARN]${NC}  $1"; }
error()   { echo -e "${RED}[ERROR]${NC} $1"; exit 1; }

echo ""
echo -e "${CYAN}╔════════════════════════════════════════════╗${NC}"
echo -e "${CYAN}║   AI Web Testing Framework — Setup         ║${NC}"
echo -e "${CYAN}╚════════════════════════════════════════════╝${NC}"
echo ""

# ── Check Python version ──────────────────────────────────────────────────────
info "Checking Python version..."
if ! command -v python3 &>/dev/null; then
    error "Python 3 is not installed. Please install Python 3.8 or higher."
fi

PYTHON_VERSION=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
MAJOR=$(echo "$PYTHON_VERSION" | cut -d. -f1)
MINOR=$(echo "$PYTHON_VERSION" | cut -d. -f2)

if [ "$MAJOR" -lt 3 ] || { [ "$MAJOR" -eq 3 ] && [ "$MINOR" -lt 8 ]; }; then
    error "Python 3.8+ required. You have Python $PYTHON_VERSION."
fi
success "Python $PYTHON_VERSION detected"

# ── Create virtual environment ────────────────────────────────────────────────
info "Creating virtual environment in ./venv ..."
if [ -d "venv" ]; then
    warn "Virtual environment already exists — skipping creation"
else
    python3 -m venv venv
    success "Virtual environment created"
fi

# ── Activate venv ────────────────────────────────────────────────────────────
source venv/bin/activate
success "Virtual environment activated"

# ── Upgrade pip ───────────────────────────────────────────────────────────────
info "Upgrading pip..."
pip install --upgrade pip --quiet
success "pip upgraded"

# ── Install dependencies ──────────────────────────────────────────────────────
info "Installing Python dependencies from requirements.txt..."
pip install -r requirements.txt --quiet
success "Python dependencies installed"

# ── Install Playwright browsers ───────────────────────────────────────────────
info "Installing Playwright browsers (Chromium, Firefox, WebKit)..."
python -m playwright install chromium
python -m playwright install-deps chromium 2>/dev/null || true
success "Playwright browsers installed"

# ── Create required directories ───────────────────────────────────────────────
info "Creating project directories..."
mkdir -p logs reports screenshots data screenshots/baseline
success "Directories created: logs/ reports/ screenshots/ data/"

# ── Create .env from example ─────────────────────────────────────────────────
if [ ! -f ".env" ]; then
    if [ -f ".env.example" ]; then
        cp .env.example .env
        success ".env file created from .env.example"
        warn "IMPORTANT: Edit .env and add your API keys for AI features"
    fi
else
    warn ".env already exists — not overwriting"
fi

# ── Create __init__.py files ─────────────────────────────────────────────────
touch examples/__init__.py 2>/dev/null || true
touch examples/page_objects/__init__.py 2>/dev/null || true

# ── Print completion message ──────────────────────────────────────────────────
echo ""
echo -e "${GREEN}╔════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║   Setup Complete!                              ║${NC}"
echo -e "${GREEN}╚════════════════════════════════════════════════╝${NC}"
echo ""
echo -e "Next steps:"
echo -e "  1. ${YELLOW}source venv/bin/activate${NC}           (activate environment)"
echo -e "  2. ${YELLOW}nano .env${NC}                          (add your API keys)"
echo -e "  3. ${YELLOW}python cli.py --help${NC}               (see all commands)"
echo -e ""
echo -e "Quick start examples:"
echo -e "  ${CYAN}# Generate AI tests for any URL${NC}"
echo -e "  python cli.py generate-ai --url https://example.com"
echo -e ""
echo -e "  ${CYAN}# Run built-in example tests${NC}"
echo -e "  python cli.py run --file examples/test_configs/google_tests.json --report"
echo -e ""
echo -e "  ${CYAN}# Find stable locators with AI${NC}"
echo -e "  python cli.py find-locators --url https://google.com --element 'search box'"
echo ""
