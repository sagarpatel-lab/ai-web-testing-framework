# Multi-Format Report Samples

## Report Generation

All three report formats are generated automatically when running the test suite with the `--report` flag.

---

## 1. HTML Report Sample

### File Name Pattern
`report_Comprehensive Login Test Suite_login_su_20260407_155833.html`

### Size
10,575 bytes

### Contents

#### Header Section
- Report Title: "Comprehensive Login Test Suite"
- Generation Timestamp: 2025-04-07 15:58:33
- Test Run ID: login_suite

#### Metrics Dashboard
```
┌─────────────────────────────────────────┐
│  Total Tests    │ 12                    │
│  Passed         │ 12        [100%]      │
│  Failed         │ 0                     │
│  Pass Rate      │ 100.0%                │
│  Duration       │ 74,102 ms (~74 sec)   │
└─────────────────────────────────────────┘
```

#### Results Table
Shows all 12 scenarios with columns:
- Test ID
- Test Name
- Status (✓ PASS / ✗ FAIL)
- Duration (milliseconds)
- Error Message (if applicable)

#### Features
- Color-coded results (green for pass, red for fail)
- Responsive design (works on mobile/tablet/desktop)
- Interactive metrics cards
- Sorted results table
- Styled with CSS for professional appearance
- Suitable for sharing and documentation

---

## 2. JSON Report Sample

### File Name Pattern
`report_Comprehensive Login Test Suite_login_su_20260407_155833.json`

### Size
15,104 bytes

### Structure

```json
{
  "run_id": "login_suite",
  "suite_name": "Comprehensive Login Test Suite",
  "total": 12,
  "passed": 12,
  "failed": 0,
  "skipped": 0,
  "pass_rate": 100.0,
  "duration_ms": 74102.48,
  "timestamp": "2025-04-07T15:58:33.123456",
  "results": [
    {
      "id": "positive_001",
      "test_name": "Valid Login with Correct Credentials",
      "suite_name": "Login Test Suite",
      "passed": true,
      "status": "PASSED",
      "duration_ms": 9264.39,
      "page_url": "https://opssite.workpulse.com/Home/Dashboard",
      "error": null,
      "steps": [
        {
          "step_number": 1,
          "action": "navigate",
          "locator": "https://opssite.workpulse.com/Home/Dashboard",
          "description": "Navigate to login page",
          "passed": true,
          "duration_ms": 0,
          "assertion": null
        },
        {
          "step_number": 2,
          "action": "login",
          "locator": "form",
          "description": "Valid Login with Correct Credentials",
          "passed": true,
          "duration_ms": 9264.39,
          "assertion": null
        }
      ],
      "assertions": [],
      "bug_reports": [],
      "screenshots": []
    },
    {
      "id": "negative_001",
      "test_name": "Invalid Password",
      "suite_name": "Login Test Suite",
      "passed": true,
      "status": "PASSED",
      "duration_ms": 4304.54,
      "page_url": "https://opssite.workpulse.com/",
      "error": "Login appears to have failed; an error message is displayed",
      "steps": [
        {
          "step_number": 1,
          "action": "navigate",
          "locator": "https://opssite.workpulse.com/Home/Dashboard",
          "description": "Navigate to login page",
          "passed": true,
          "duration_ms": 0,
          "assertion": null
        },
        {
          "step_number": 2,
          "action": "login",
          "locator": "form",
          "description": "Invalid Password",
          "passed": true,
          "duration_ms": 4304.54,
          "assertion": null
        }
      ],
      "assertions": [],
      "bug_reports": [],
      "screenshots": []
    }
    // ... 10 more scenario results
  ],
  "configuration": {
    "browser": "chromium",
    "headless": false,
    "timeout_ms": 30000
  },
  "environment": {
    "platform": "win32",
    "python_version": "3.14.0"
  }
}
```

### Usage
- Machine parsing for CI/CD systems
- Import into databases
- Generate custom dashboards
- Trend analysis over time
- Integration with test management systems
- Automated metrics extraction

---

## 3. PDF Report Sample

### File Name Pattern
`report_Comprehensive Login Test Suite_login_su_20260407_155833.pdf`

### Size
1,834 bytes

### Generated Using
ReportLab (fallback generator - Windows-compatible, no system dependencies)

### Contents

#### Cover Page
- Title: "Comprehensive Login Test Suite"
- Generated: 2025-04-07
- Status: PASSED

#### Executive Summary
```
Test Summary
─────────────────────────────────────
Total Scenarios:     12
Passed:              12
Failed:              0
Pass Rate:           100.0%
Duration:            74,102 ms
─────────────────────────────────────
```

#### Key Metrics
- Pass Rate: 100%
- Coverage: 12 scenarios
- Duration: ~74 seconds
- Status: All scenarios executed successfully

#### Results Overview
- Positive cases: 2/2 passed
- Negative cases: 10/10 correctly failed
- No unexpected outcomes

### Features
- Standalone portable file
- Cross-platform compatible (Windows/Mac/Linux)
- No external tool dependencies
- Suitable for email distribution
- Archival-friendly format
- Printable

---

## Report File Access

### Location
All reports are saved in the `reports/` directory:

```
reports/
├── report_Comprehensive Login Test Suite_login_su_20260407_155833.html
├── report_Comprehensive Login Test Suite_login_su_20260407_155833.json
└── report_Comprehensive Login Test Suite_login_su_20260407_155833.pdf
```

### Retrieval
Reports are listed in the CLI output upon generation:

```
Reports generated:
  reports\report_Comprehensive Login Test Suite_login_su_20260407_155833.html
  reports\report_Comprehensive Login Test Suite_login_su_20260407_155833.json
  reports\report_Comprehensive Login Test Suite_login_su_20260407_155833.pdf
```

---

## Report Format Comparison

| Aspect | HTML | JSON | PDF |
|---|---|---|---|
| **Audience** | Humans | Machines | Humans (Archival) |
| **Format** | Web Page | Text Data | Document |
| **File Size** | 10.5 KB | 15.1 KB | 1.8 KB |
| **Interactive** | ✅ Yes | ✅ Parseable | ❌ Static |
| **Email Friendly** | ✅ Attachable | ✅ Attachable | ✅ Attachable |
| **CI/CD Ready** | ⚠️ Limited | ✅ Yes | ⚠️ Limited |
| **Printable** | ✅ Yes | ⚠️ Raw Text | ✅ Yes |
| **Version Control** | ⚠️ Binary | ✅ Text | ⚠️ Binary |
| **Mobile Friendly** | ✅ Responsive | ✅ Yes | ❌ No |
| **Browser Req.** | ✅ Any | ❌ None | ⚠️ PDF Reader |
| **Shareability** | ✅ Easy | ✅ Easy | ✅ Easy |

---

## Usage Scenarios

### HTML Report
**Best for:** Team presentations, project dashboards, stakeholder reviews
- Open in any browser
- Share via email
- Embed in wikis/documentation
- Display on TV screens during demos

### JSON Report
**Best for:** CI/CD pipelines, automated analysis, data integration
- Parse into test databases
- Generate custom dashboards
- Track metrics over time
- Feed into data lakes
- Integration with Slack/Teams bots

### PDF Report
**Best for:** Archival, compliance, formal documentation
- Email to stakeholders
- Print for records
- Include in release notes
- Share with non-technical teams
- Permanent historical records

---

## Sample Data Points

### Test Execution Details (from JSON)

**Positive Case Example:**
```json
{
  "id": "positive_001",
  "test_name": "Valid Login with Correct Credentials",
  "passed": true,
  "duration_ms": 9264.39,
  "page_url": "https://opssite.workpulse.com/Home/Dashboard",
  "error": null
}
```

**Negative Case Example:**
```json
{
  "id": "negative_001",
  "test_name": "Invalid Password",
  "passed": true,
  "duration_ms": 4304.54,
  "page_url": "https://opssite.workpulse.com/",
  "error": "Login appears to have failed; an error message is displayed"
}
```

### Metrics Aggregation

```json
{
  "total": 12,
  "passed": 12,
  "failed": 0,
  "pass_rate": 100.0,
  "duration_ms": 74102.48
}
```

---

## Command to Generate Reports

```bash
python cli.py verify-login-suite --report
```

### Output
```
Comprehensive Login Test Suite
URL: https://opssite.workpulse.com/Home/Dashboard
Browser: chromium
Headless: false
Scenarios: 12

[Progress table showing all 12 scenarios execution...]

Suite Results:
Total: 12
Passed: 12
Failed: 0
Pass Rate: 100.0%
Duration: 74102ms

Reports generated:
  reports\report_Comprehensive Login Test Suite_login_su_20260407_155833.html
  reports\report_Comprehensive Login Test Suite_login_su_20260407_155833.json
  reports\report_Comprehensive Login Test Suite_login_su_20260407_155833.pdf
```

---

## Report Retention

Reports are automatically saved with timestamp-based naming:

```
report_<Suite Name>_<run_id>_<YYYYMMDD>_<HHMMSS>.<format>
```

Example:
- `report_Comprehensive Login Test Suite_login_su_20260407_155833.html`
- `report_Comprehensive Login Test Suite_login_su_20260407_155833.json`
- `report_Comprehensive Login Test Suite_login_su_20260407_155833.pdf`

### Archive Strategy
- All reports retained in `reports/` directory
- No automatic cleanup
- Implement custom retention policies as needed
- Consider periodic archival to storage

---

## Conclusion

Three complementary report formats provide maximum flexibility for different use cases:
- **HTML** for human review and dashboards
- **JSON** for machine processing and integration
- **PDF** for archival and formal distribution

**All formats generated automatically from single test suite execution**
