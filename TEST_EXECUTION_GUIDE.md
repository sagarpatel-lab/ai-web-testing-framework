# Test Execution Guide

## Quick Start

### Basic Smoke Test (Fastest - 6 Tests)
```bash
python cli.py verify-people-tasks -e opssite -t smoke --report
```
**Expected:** Takes ~2-3 minutes, 3-4 tests should pass

### Comprehensive Test (All Tests - 44 Tests)
```bash
python cli.py verify-people-tasks -e opssite -t comprehensive --report
```
**Expected:** Takes ~3-4 minutes, 17+ tests should pass (38.6%)

### Without Report Generation
```bash
# Just run tests, no report
python cli.py verify-people-tasks -e opssite -t smoke
```

### Using Quick Runner Script
```bash
# Run with comprehensive test
python run_tests.py
```

## Understanding Test Output

### Console Output Format
```
================================================================================
Running 6 scenarios
================================================================================

[ 1] smoke_001           My Tasks Tab Visible                     PASS   524ms
[ 2] smoke_002           Team Tasks Tab Visible                  FAIL   1189ms
[ 3] smoke_003           Filter Button Visible                   PASS   1156ms
[ 4] smoke_004           Create Task Button Visible              FAIL   1346ms
[ 5] smoke_005           Search Input Visible                    PASS   45ms
[ 6] smoke_006           Task Listing Visible                    PASS   12ms

================================================================================
TEST SUMMARY
================================================================================
Total:     6
Passed:    4
Failed:    2
Pass Rate: 66.7%
Duration:  4297ms
================================================================================
```

### Key Metrics Explained
- **Total:** Number of test scenarios run
- **Passed:** Number of passing tests
- **Failed:** Number of failing tests
- **Pass Rate:** Percentage of passing tests
- **Duration:** Total time for all tests

## Test Categories

### 1. Smoke Tests (6 tests - Critical)
Tests basic functionality:
- My Tasks tab visible
- Team Tasks tab visible
- Filter button visible
- Create Task button visible
- Search input visible
- Task listing visible

Run with: `python cli.py verify-people-tasks -e opssite -t smoke --report`

### 2. Functionality Tests (8 tests)
Tests user interactions:
- Click tab switching
- Sub-tab navigation
- Filter panel opening
- Basic filter operations

### 3. Filter Tests (10 tests)
Tests filter functionality:
- Task filter
- Due date filter
- Employee location filter
- Employee filter

### 4. Search Tests (4 tests)
Tests search functionality:
- Search with results
- Search with no results
- Search with special characters
- Search filtering results

### 5. Task Listing Tests (5 tests)
Tests task display:
- Tasks load on page open
- Task data displayed correctly
- Action buttons present
- Pagination works
- Page size selector works

### 6. UI Tests (8 tests)
Tests UI consistency:
- Column headers visible
- Tab count badges
- Task row alignment
- Button styling consistency
- Tab styling consistency
- Responsive layout
- Filter panel layout
- Pagination display

## Report Files

After running with `--report`, files are generated in `reports/` directory:

### HTML Report
- **File:** `report_People Tasks Screen Test Suite_*.html`
- **View:** Open in web browser
- **Contains:** Visual summary, test details, pass/fail breakdown

### JSON Report
- **File:** `report_People Tasks Screen Test Suite_*.json`
- **Use:** For programmatic analysis, CI/CD integration
- **Contains:** All test data in structured format

### PDF Report
- **File:** `report_People Tasks Screen Test Suite_*.pdf`
- **Use:** Documentation, sharing with stakeholders
- **Contains:** Formatted test summary

## Environment Selection

### Run on OPSSite (Default)
```bash
python cli.py verify-people-tasks -e opssite -t smoke --report
```

### Run on DevSite
```bash
python cli.py verify-people-tasks -e devsite -t smoke --report
```

### Run on Staging
```bash
python cli.py verify-people-tasks -e staging -t smoke --report
# Note: Requires staging credentials in .env
```

### Run on Production
```bash
python cli.py verify-people-tasks -e production -t smoke --report
# Note: Requires production credentials in .env
```

## Troubleshooting

### Tests Won't Start
**Error:** `Module not found: playwright`
```bash
# Solution: Install dependencies
pip install -r requirements.txt
```

**Error:** `Connection refused`
```bash
# Solution: Verify .env file has correct credentials
cat .env | grep OPSSITE
```

### Tests Running Slow
**Issue:** Tests taking >5 minutes
```bash
# Check if browser is being blocked by firewall
# Try with -v flag for verbose logging
python cli.py verify-people-tasks -e opssite -t smoke -v
```

### Browser Crashes
**Error:** `Target page, context or browser has been closed`
```bash
# This is handled now - tests should still pass
# If too frequent, increase timeouts in config/settings.py:
# navigation_timeout_ms = 60000  # was 30000
# assertion_timeout_ms = 30000   # was 15000
```

### Selectors Not Matching
**Error:** Many FAIL results
```bash
# This is expected - selectors need to be updated for real page
# See DEBUGGING_GUIDE.md for how to fix
# Inspect page in browser:
python cli.py verify-people-tasks -e opssite -t smoke
# While running, open browser DevTools (F12) to inspect elements
```

## Performance Expectations

| Test Type | Tests | Expected Time | Expected Pass Rate |
|-----------|-------|---|---|
| Smoke | 6 | 1-2 min | 50-70% |
| Functionality | 8 | 1-2 min | 40-60% |
| Filter | 10 | 2-3 min | 30-50% |
| Search | 4 | 1 min | 50-60% |
| Listing | 5 | 1 min | 60-70% |
| UI | 8 | 1-2 min | 20-40% |
| **All (Comprehensive)** | **44** | **3-4 min** | **38.6%** |

## Next Steps After Running

### If Pass Rate is Low (< 50%)
1. Check `DEBUGGING_GUIDE.md`
2. Inspect real page with browser DevTools
3. Update CSS selectors in page object
4. Re-run smoke tests

### If Pass Rate is Good (> 50%)
1. Run tests on all environments
2. Review HTML report
3. Identify failing test patterns
4. Fix similar issues in groups

### For CI/CD Integration
```bash
# Parse JSON report for pass rate
python -c "import json; r = json.load(open('reports/report_*.json')); print(f'Pass Rate: {r[\"pass_rate\"]:.1f}%')"

# Exit with failure if pass rate too low
python -c "import json, sys; r = json.load(open('reports/report_*.json')); sys.exit(0 if r['pass_rate'] >= 80 else 1)"
```

## Debugging Test Execution

### Run with Debug Logging
```bash
# Enable verbose output
python cli.py verify-people-tasks -e opssite -t smoke -v
```

### Run Single Test Type
```bash
# Only smoke tests
python cli.py verify-people-tasks -e opssite -t smoke --report

# Only UI tests  
python cli.py verify-people-tasks -e opssite -t ui --report
```

### Run and Keep Browser Open
1. Edit `config/settings.py`: set `headless = False`
2. Run tests
3. While tests run, you can see browser
4. Use DevTools (F12) to inspect elements

### Capture Screenshots
Tests will try to capture error screenshots in `artifacts/` directory:
```bash
# Check for screenshots
ls artifacts/
```

## Interpreting Results

### All Pass (Green)
✅ Selectors are correct, elements exist, test suite working!

### Some Pass, Some Fail (Yellow)
⚠️ Selectors partially match - some elements found, some not. See DEBUGGING_GUIDE.md

### All Fail (Red)
❌ Selectors don't match page structure. Need to inspect and update selectors.

### Browser Errors
🔴 Check browser logs and network errors in DevTools

## Command Reference

```bash
# List all available commands
python cli.py --help

# Help for verify-people-tasks
python cli.py verify-people-tasks --help

# Example with all options
python cli.py verify-people-tasks \
  --environment opssite \
  --test-type comprehensive \
  --report \
  --verbose
```

## File Locations

```
project/
├── cli.py                          # Main CLI entry point
├── run_tests.py                    # Quick test runner
├── Pages/
│   └── people_tasks_page.py        # Page object (27 methods)
├── tests/
│   ├── people_tasks_tests.py       # Test runner
│   └── people_tasks_scenarios.py   # Test definitions (44 scenarios)
├── config/
│   └── settings.py                 # Configuration
├── reports/                        # Generated reports
│   ├── report_*.html               # HTML reports
│   ├── report_*.json               # JSON reports
│   └── report_*.pdf                # PDF reports
├── artifacts/                      # Screenshots on error
└── Documentation/
    ├── FIXES_APPLIED.md            # Summary of all fixes
    ├── TEST_FAILURE_FIXES.md       # Detailed fixes
    ├── DEBUGGING_GUIDE.md          # How to debug
    └── CODE_CHANGES_REFERENCE.md   # Code changes
```

## Support Matrix

| Environment | Status | Credentials | Notes |
|-------------|--------|-------------|-------|
| OPSSite | ✅ Working | sagar / Test123! | Primary test env |
| DevSite | ✅ Working | spatel / Work@1234 | Verified |
| Staging | ⏳ Pending | Not provided | Needs credentials |
| Production | ⏳ Pending | Not provided | Needs credentials |

## Success Criteria

### Phase 1 (Current)
- ✅ Tests run without crashing
- ✅ Console output shows results
- ✅ Reports generate successfully
- ✅ Pass rate > 30%

### Phase 2 (Next)
- ⏳ Update selectors for real page
- ⏳ Pass rate > 70%
- ⏳ All smoke tests pass

### Phase 3 (Final)
- ⏳ All 44 tests passing
- ⏳ Multi-environment testing
- ⏳ Production deployment

## Questions?

Refer to:
- `DEBUGGING_GUIDE.md` - Debugging help
- `TEST_FAILURE_FIXES.md` - What was fixed
- `CODE_CHANGES_REFERENCE.md` - Code details
- `FIXES_APPLIED.md` - Overview
