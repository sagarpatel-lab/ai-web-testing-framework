# CLI Commands Quick Reference

## Login Test Suite Commands

### 1. Verify Single Login (Existing Command)

**Run a single positive login verification**

```bash
python cli.py verify-login --report
```

**Options:**
- `--url <URL>` - Override LOGIN_URL from .env
- `--username <USERNAME>` - Override LOGIN_USERNAME from .env
- `--password <PASSWORD>` - Override LOGIN_PASSWORD from .env
- `--report` - Generate HTML, JSON, PDF reports

**Example with custom credentials:**
```bash
python cli.py verify-login --url https://opssite.workpulse.com/Home/Dashboard \
                            --username sagar \
                            --password Test123! \
                            --report
```

**Output:**
- Login status (PASS/FAIL)
- Report paths (if --report flag set)

---

### 2. Verify Login Test Suite (NEW Command)

**Run comprehensive test suite with 12 scenarios (2 positive + 10 negative)**

```bash
python cli.py verify-login-suite --report
```

**Options:**
- `--report` - Generate HTML, JSON, PDF reports
- `--verbose` / `-v` - Show detailed scenario execution output
- `--help` - Display help information

**Examples:**

```bash
# Basic execution with reports
python cli.py verify-login-suite --report

# Verbose execution with progress output
python cli.py verify-login-suite --verbose

# Both verbose and report generation
python cli.py verify-login-suite --report --verbose

# Help information
python cli.py verify-login-suite --help
```

**Output:**
- Progress table (12 rows showing each scenario)
- Suite summary with metrics
- Report file paths (3 files if --report flag set)

---

## Command Comparison

| Aspect | verify-login | verify-login-suite |
|---|---|---|
| **Purpose** | Single login test | Comprehensive suite |
| **Scenarios** | 1 positive | 2 positive + 10 negative |
| **Execution Time** | ~9-10 seconds | ~74 seconds |
| **Reports** | All 3 formats | All 3 formats |
| **Use Case** | Quick check | Full validation |
| **CI/CD** | One test | Complete coverage |

---

## Environment Configuration (.env)

### Required Variables
```env
# Login Credentials
LOGIN_USERNAME=sagar
LOGIN_PASSWORD=Test123!
LOGIN_ACCESSID=4444

# Login URL
LOGIN_URL=https://opssite.workpulse.com/Home/Dashboard

# Success Indicator
LOGIN_SUCCESS_URL_CONTAINS=Home/Dashboard

# Browser Configuration
BROWSER=chromium
HEADLESS=false

# Report Configuration
REPORT_DIR=reports
REPORT_FORMATS=html,json,pdf

# Timeouts
NAVIGATION_TIMEOUT_MS=30000
ASSERTION_TIMEOUT_MS=15000
```

---

## Report Access

### After Running Commands

Reports are automatically generated in the `reports/` directory:

```
reports/
├── report_Login Verification Suite_login_ve_*.html
├── report_Login Verification Suite_login_ve_*.json
├── report_Login Verification Suite_login_ve_*.pdf
├── report_Comprehensive Login Test Suite_login_su_*.html
├── report_Comprehensive Login Test Suite_login_su_*.json
└── report_Comprehensive Login Test Suite_login_su_*.pdf
```

### File Naming Pattern
```
report_<Suite Name>_<Run ID>_<Date>_<Time>.<Format>
```

Example:
```
report_Comprehensive Login Test Suite_login_su_20260407_155833.html
```

---

## Expected Output Examples

### verify-login Output
```
╭────────────────────────────────────────────────────────╮
│ Login Verification                                     │
├────────────────────────────────────────────────────────┤
│ URL: https://opssite.workpulse.com/Home/Dashboard     │
│ Browser: chromium                                      │
│ Headless: false                                        │
╰────────────────────────────────────────────────────────╯
✓ Login verification passed

Reports generated:
  reports\report_Login Verification Suite_login_ve_*.html
  reports\report_Login Verification Suite_login_ve_*.json
  reports\report_Login Verification Suite_login_ve_*.pdf
```

### verify-login-suite Output
```
╭────────────────────────────────────────────────────────╮
│ Comprehensive Login Testing                            │
├────────────────────────────────────────────────────────┤
│ URL: https://opssite.workpulse.com/Home/Dashboard     │
│ Browser: chromium                                      │
│ Headless: false                                        │
│ Scenarios: 12                                          │
╰────────────────────────────────────────────────────────╯

Scenario Execution Progress
┌──────┬─────────────────┬────────────────────────────┬────────────┐
│ #    │ ID              │ Name                       │ Status     │
├──────┼─────────────────┼────────────────────────────┼────────────┤
│ 1    │ positive_001    │ Valid Login...             │ ✓ PASS     │
│ 2    │ positive_002    │ Valid Login (Alt Access)   │ ✓ PASS     │
│ 3    │ negative_001    │ Invalid Password           │ ✓ PASS     │
│ 4    │ negative_002    │ Invalid Username           │ ✓ PASS     │
│ 5    │ negative_003    │ Invalid Access ID          │ ✓ PASS     │
│ 6    │ negative_004    │ Empty Username             │ ✓ PASS     │
│ 7    │ negative_005    │ Empty Password             │ ✓ PASS     │
│ 8    │ negative_006    │ Empty Access ID            │ ✓ PASS     │
│ 9    │ negative_007    │ All Fields Empty           │ ✓ PASS     │
│ 10   │ negative_008    │ SQL Injection              │ ✓ PASS     │
│ 11   │ negative_009    │ Special Characters         │ ✓ PASS     │
│ 12   │ negative_010    │ Very Long Username         │ ✓ PASS     │
└──────┴─────────────────┴────────────────────────────┴────────────┘

╭────────────────────────────────────────────────────────╮
│ Suite Results                                          │
├────────────────────────────────────────────────────────┤
│ Total: 12                                              │
│ Passed: 12                                             │
│ Failed: 0                                              │
│ Pass Rate: 100.0%                                      │
│ Duration: 74102ms                                      │
╰────────────────────────────────────────────────────────╯

Reports generated:
  reports\report_Comprehensive Login Test Suite_login_su_*.html
  reports\report_Comprehensive Login Test Suite_login_su_*.json
  reports\report_Comprehensive Login Test Suite_login_su_*.pdf
```

---

## Troubleshooting

### Issue: Login fails with credentials

**Solution:** Verify `.env` file has correct credentials:
```bash
cat .env | grep LOGIN_
```

Expected output:
```
LOGIN_USERNAME=sagar
LOGIN_PASSWORD=Test123!
LOGIN_ACCESSID=4444
```

### Issue: Reports not generated

**Solution:** Check if `--report` flag is used:
```bash
python cli.py verify-login-suite --report
```

### Issue: Command not found

**Solution:** Ensure you're in the project root directory:
```bash
cd D:\projects\AI-WebTesting
python cli.py verify-login-suite --help
```

### Issue: Browser hangs

**Solution:** Check `HEADLESS` setting in `.env`:
```
HEADLESS=false
```

For server environments, set to `true`.

---

## CLI Help Commands

### Get Help for verify-login-suite
```bash
python cli.py verify-login-suite --help
```

### Get Help for verify-login
```bash
python cli.py verify-login --help
```

### Get Help for all commands
```bash
python cli.py --help
```

---

## Example Workflows

### Workflow 1: Quick Single Test Check
```bash
# Run one positive login test
python cli.py verify-login --report

# Check reports in browser
# Open reports/report_Login Verification Suite_*.html
```

**Time:** ~10 seconds

---

### Workflow 2: Full Comprehensive Testing
```bash
# Run full 12-scenario suite
python cli.py verify-login-suite --report --verbose

# View progress in terminal
# Check reports in reports/ directory when complete
```

**Time:** ~74 seconds

---

### Workflow 3: CI/CD Integration
```bash
# In pipeline
python cli.py verify-login-suite --report

# Capture exit code
# (0 = all pass, 1 = any failed)
echo $?

# Archive reports
cp reports/report_*.json artifacts/
cp reports/report_*.html artifacts/
```

---

### Workflow 4: Detailed Analysis
```bash
# Run with verbose output
python cli.py verify-login-suite --report --verbose > test_log.txt

# View JSON report data
cat reports/report_*.json | python -m json.tool

# Check individual test details
```

---

## Performance Notes

### Single verify-login
- Execution: ~9-10 seconds
- Report generation: ~1-2 seconds
- Total: ~10-12 seconds

### verify-login-suite (12 scenarios)
- Execution: ~74 seconds (avg 6.2 sec/scenario)
  - Positive cases: ~9.3 sec each
  - Negative cases: ~4.4 sec each
- Report generation: ~2-3 seconds
- Total: ~76-77 seconds

### Optimization Tips
- Browser startup/teardown is main overhead
- Negative cases faster (early failure detection)
- Consider parallel execution for larger suites
- Use JSON reports for data-heavy analysis

---

## Exit Codes

| Code | Meaning | Action |
|---|---|---|
| **0** | All tests passed correctly | ✅ Continue |
| **1** | Unexpected failures | ❌ Investigate |

### In CI/CD
```bash
python cli.py verify-login-suite --report
if [ $? -eq 0 ]; then
    echo "✅ All tests passed"
else
    echo "❌ Tests failed"
    exit 1
fi
```

---

## Tips & Tricks

### Monitor Live Execution
```bash
# Run with verbose flag to see each scenario
python cli.py verify-login-suite --verbose
```

### Parse JSON Results
```powershell
# PowerShell: Extract pass rate
$json = Get-Content reports/report_*.json | ConvertFrom-Json
$json.pass_rate
```

### View HTML Report
```bash
# Open in browser (Windows)
start reports\report_*.html

# Open in browser (Mac)
open reports/report_*.html

# Open in browser (Linux)
xdg-open reports/report_*.html
```

### Convert JSON to CSV
```bash
# Extract test names and pass status
python -c "
import json
import glob
with open(glob.glob('reports/report_*.json')[0]) as f:
    data = json.load(f)
    for r in data['results']:
        print(f\"{r['id']},{r['test_name']},{r['passed']}\")
"
```

---

## Documentation Files

Reference the following files for detailed information:

1. **COMPREHENSIVE_SOLUTION_SUMMARY.md**
   - Complete overview of the solution
   - Architecture and implementation
   - Results and metrics

2. **TEST_SUITE_EXECUTION_SUMMARY.md**
   - Detailed test execution results
   - Performance metrics
   - Implementation details

3. **SCENARIO_REFERENCE_GUIDE.md**
   - Detailed scenario specifications
   - Security classifications
   - Coverage analysis

4. **REPORT_FORMAT_GUIDE.md**
   - HTML, JSON, PDF report details
   - Format comparison
   - Usage scenarios

---

**Quick Start:**
```bash
python cli.py verify-login-suite --report
```

**Open Reports:**
```
reports/report_Comprehensive Login Test Suite_*.html
reports/report_Comprehensive Login Test Suite_*.json
reports/report_Comprehensive Login Test Suite_*.pdf
```

**Done! ✅**
