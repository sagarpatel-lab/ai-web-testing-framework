# Multi-Environment Login Test Suite Guide

## Overview

The test suite now supports **4 environments** with **3 test types**:

### Environments
1. **OPSSITE** - https://opssite.workpulse.com/Home/Dashboard
2. **DEVSITE** - https://devsite.workpulse.com/Home/Dashboard
3. **STAGING** - https://site-staging.workpulse.com/Home/Dashboard
4. **PRODUCTION** - https://site.workpulse.com/Home/Dashboard

### Test Types
- **SMOKE** - Quick basic tests
- **INTEGRATION** - Comprehensive functional and security tests (OPSSite & DevSite only)
- **SANITY** - Final verification tests (Staging & Production only)

### Recommended Test Matrix

| Environment | Test Types | When | Purpose |
|---|---|---|---|
| **OPSSite** | Smoke + Integration | Before Dev testing | Full validation |
| **DevSite** | Smoke + Integration | After OPSSite passes | Comprehensive testing |
| **Staging** | Smoke + Sanity | Before production push | Pre-production verification |
| **Production** | Smoke + Sanity | After code deployed | Production verification |

---

## 🚀 Quick Start

### Run OPSSite Tests (Smoke)
```bash
python cli.py verify-login-multi-env --environment opssite --report
```

### Run OPSSite Full Testing (Smoke + Integration)
```bash
python cli.py verify-login-multi-env --environment opssite --test-types smoke,integration --report
```

### Run DevSite Tests
```bash
python cli.py verify-login-multi-env --environment devsite --test-types smoke,integration --report
```

### Run Staging Tests
```bash
python cli.py verify-login-multi-env --environment staging --test-types smoke,sanity --report
```

### Run Production Tests
```bash
python cli.py verify-login-multi-env --environment production --test-types smoke,sanity --report --verbose
```

---

## 📋 Commands

### New Command: verify-login-multi-env

```bash
python cli.py verify-login-multi-env [OPTIONS]
```

### Options

#### --environment / -e (REQUIRED)
Environment to test: `opssite`, `devsite`, `staging`, or `production`

```bash
python cli.py verify-login-multi-env --environment opssite
```

#### --test-types / -t (OPTIONAL)
Comma-separated test types to run: `smoke`, `integration`, `sanity`

If not specified, defaults to environment's recommended test types:
- OPSSite/DevSite: `smoke,integration`
- Staging/Production: `smoke,sanity`

```bash
# Specific test types
python cli.py verify-login-multi-env -e opssite -t smoke,integration

# Default (uses environment defaults)
python cli.py verify-login-multi-env -e staging
```

#### --report (OPTIONAL)
Generate HTML, JSON, and PDF reports

```bash
python cli.py verify-login-multi-env -e opssite --report
```

#### --verbose / -v (OPTIONAL)
Show detailed progress output for each scenario

```bash
python cli.py verify-login-multi-env -e devsite --report --verbose
```

#### --help
Display help information

```bash
python cli.py verify-login-multi-env --help
```

---

## 🔧 Configuration

### .env File Setup

All environment configurations are in `.env`:

```env
# Environment URLs
OPSSITE_URL=https://opssite.workpulse.com/Home/Dashboard
DEVSITE_URL=https://devsite.workpulse.com/Home/Dashboard
STAGING_URL=https://site-staging.workpulse.com/Home/Dashboard
PRODUCTION_URL=https://site.workpulse.com/Home/Dashboard

# OPSSite Credentials
OPSSITE_USERNAME=sagar
OPSSITE_PASSWORD=Test123!
OPSSITE_ACCESSID=4444

# DevSite Credentials (to be provided)
DEVSITE_USERNAME=
DEVSITE_PASSWORD=
DEVSITE_ACCESSID=

# Staging Credentials (to be provided)
STAGING_USERNAME=
STAGING_PASSWORD=
STAGING_ACCESSID=

# Production Credentials (to be provided)
PRODUCTION_USERNAME=
PRODUCTION_PASSWORD=
PRODUCTION_ACCESSID=
```

### Adding New Environment Credentials

When you have credentials for a new environment, update the `.env` file:

```env
# Example: Adding DevSite credentials
DEVSITE_USERNAME=devuser
DEVSITE_PASSWORD=DevPassword123!
DEVSITE_ACCESSID=5555
```

---

## 📊 Test Scenarios by Type

### SMOKE Tests (All Environments)
- ✅ Valid login with correct credentials
- ❌ Invalid password
- ❌ Invalid username
- ❌ Empty all fields

**Purpose:** Quick basic validation that login works

**Duration:** ~30 seconds for all 4 smoke scenarios

---

### INTEGRATION Tests (OPSSite & DevSite Only)
All SMOKE tests + additional scenarios:
- ✅ Valid login with different access ID
- ❌ Invalid access ID
- ❌ Empty username field
- ❌ Empty password field
- ❌ SQL injection attempt
- ❌ XSS attack attempt
- ❌ Very long username (boundary)

**Purpose:** Comprehensive functional and security testing

**Duration:** ~60 seconds for all integration scenarios

---

### SANITY Tests (Staging & Production Only)
- ✅ Valid login with correct credentials
- ❌ Invalid credentials (basic sanity)
- ❌ Empty all fields

**Purpose:** Quick verification that login still works before/after deployment

**Duration:** ~20 seconds for all 3 sanity scenarios

---

## 📈 Example Workflows

### Pre-Development Testing (OPSSite)

```bash
# Run on OPSSite before starting development
python cli.py verify-login-multi-env -e opssite -t smoke,integration --report --verbose

# Review reports
# Check: reports/report_OPSSITE - SMOKE, INTEGRATION Test Suite_*.{html,json,pdf}
```

### Development Testing (OPSSite)

```bash
# Quick smoke test after code changes
python cli.py verify-login-multi-env -e opssite -t smoke --report

# Full test before commit
python cli.py verify-login-multi-env -e opssite -t smoke,integration --report
```

### Integration Testing (DevSite)

```bash
# After OPSSite passes, test on DevSite
python cli.py verify-login-multi-env -e devsite -t smoke,integration --report --verbose

# Monitor detailed progress
# Review results to ensure compatibility
```

### Pre-Production Testing (Staging)

```bash
# Final verification before production push
python cli.py verify-login-multi-env -e staging -t smoke,sanity --report

# Run with verbose for visibility
python cli.py verify-login-multi-env -e staging -t smoke,sanity --report --verbose
```

### Production Monitoring (Production)

```bash
# Verify after production deployment
python cli.py verify-login-multi-env -e production -t smoke,sanity --report

# Quick smoke test for continuous monitoring
python cli.py verify-login-multi-env -e production -t smoke --report
```

---

## 📊 Reports Generated

For each test run, 3 report formats are generated:

### Example Report Naming

```
reports/
├── report_OPSSITE - SMOKE, INTEGRATION Test Suite_opssite_20250407_160000.html
├── report_OPSSITE - SMOKE, INTEGRATION Test Suite_opssite_20250407_160000.json
├── report_OPSSITE - SMOKE, INTEGRATION Test Suite_opssite_20250407_160000.pdf
├── report_DEVSITE - SMOKE, INTEGRATION Test Suite_devsite_20250407_163000.html
├── report_DEVSITE - SMOKE, INTEGRATION Test Suite_devsite_20250407_163000.json
├── report_DEVSITE - SMOKE, INTEGRATION Test Suite_devsite_20250407_163000.pdf
├── report_STAGING - SMOKE, SANITY Test Suite_staging_20250407_170000.html
└── ...
```

Each report includes:
- Environment tested
- Test types run
- All scenarios executed
- Pass/fail status
- Timing metrics
- Error details

---

## ✅ Verification Checklist

Before testing each environment:

- [ ] Environment URL configured correctly in `.env`
- [ ] Credentials configured for the environment
- [ ] Internet connectivity to the environment
- [ ] User account active in the environment
- [ ] No network/firewall restrictions
- [ ] Browser settings correct (headless/headed)

---

## 🔐 Security Notes

- ✅ Credentials stored locally in `.env` (not in version control)
- ✅ Test includes SQL injection prevention verification
- ✅ Test includes XSS prevention verification
- ✅ Secure credential handling during test execution
- ✅ Never logs passwords or access IDs

---

## 🐛 Troubleshooting

### Issue: "Unknown environment"
**Solution:** Check environment name spelling: `opssite`, `devsite`, `staging`, or `production`

```bash
# Correct
python cli.py verify-login-multi-env -e opssite

# Wrong
python cli.py verify-login-multi-env -e ops-site
```

### Issue: "URL not configured for environment"
**Solution:** Ensure environment URL is set in `.env`

```env
OPSSITE_URL=https://opssite.workpulse.com/Home/Dashboard
```

### Issue: "Username not configured for environment"
**Solution:** Add credentials to `.env`

```env
OPSSITE_USERNAME=your_username
OPSSITE_PASSWORD=your_password
OPSSITE_ACCESSID=your_access_id
```

### Issue: Tests pass locally but fail in CI/CD
**Solution:** Ensure environment variables are set in CI/CD pipeline:

```yaml
# GitHub Actions
env:
  OPSSITE_USERNAME: ${{ secrets.OPSSITE_USERNAME }}
  OPSSITE_PASSWORD: ${{ secrets.OPSSITE_PASSWORD }}
  OPSSITE_ACCESSID: ${{ secrets.OPSSITE_ACCESSID }}
```

---

## 📚 Related Documentation

- For original single-environment testing: See `CLI_QUICK_REFERENCE.md`
- For scenario details: See `SCENARIO_REFERENCE_GUIDE.md`
- For report details: See `REPORT_FORMAT_GUIDE.md`
- For architecture: See `COMPREHENSIVE_SOLUTION_SUMMARY.md`

---

## 🎯 Best Practices

1. **Test in order:** OPSSite → DevSite → Staging → Production
2. **Use full tests on OPSSite/DevSite:** Smoke + Integration
3. **Use sanity tests on Staging/Production:** Smoke + Sanity only
4. **Generate reports:** Always use `--report` for documentation
5. **Monitor closely:** Use `--verbose` on production tests
6. **Archive reports:** Keep historical reports for audit trail

---

## 🚀 CI/CD Integration

### GitHub Actions Example

```yaml
name: Multi-Environment Login Tests

on:
  push:
    branches: [main, develop]
  schedule:
    - cron: '0 */6 * * *'  # Every 6 hours

jobs:
  test:
    runs-on: ubuntu-latest
    env:
      OPSSITE_USERNAME: ${{ secrets.OPSSITE_USERNAME }}
      OPSSITE_PASSWORD: ${{ secrets.OPSSITE_PASSWORD }}
      OPSSITE_ACCESSID: ${{ secrets.OPSSITE_ACCESSID }}
      DEVSITE_USERNAME: ${{ secrets.DEVSITE_USERNAME }}
      DEVSITE_PASSWORD: ${{ secrets.DEVSITE_PASSWORD }}
      DEVSITE_ACCESSID: ${{ secrets.DEVSITE_ACCESSID }}
      STAGING_USERNAME: ${{ secrets.STAGING_USERNAME }}
      STAGING_PASSWORD: ${{ secrets.STAGING_PASSWORD }}
      STAGING_ACCESSID: ${{ secrets.STAGING_ACCESSID }}
      PRODUCTION_USERNAME: ${{ secrets.PRODUCTION_USERNAME }}
      PRODUCTION_PASSWORD: ${{ secrets.PRODUCTION_PASSWORD }}
      PRODUCTION_ACCESSID: ${{ secrets.PRODUCTION_ACCESSID }}

    steps:
      - uses: actions/checkout@v2

      - name: Test OPSSite
        run: python cli.py verify-login-multi-env -e opssite -t smoke,integration --report

      - name: Test DevSite
        run: python cli.py verify-login-multi-env -e devsite -t smoke,integration --report

      - name: Test Staging
        run: python cli.py verify-login-multi-env -e staging -t smoke,sanity --report

      - name: Upload Reports
        uses: actions/upload-artifact@v2
        with:
          name: login-test-reports
          path: reports/
```

---

## 📞 Support

For questions about:
- **Commands:** Run `python cli.py verify-login-multi-env --help`
- **Scenarios:** See `tests/login_scenarios_multi_env.py`
- **Configuration:** See `.env` file with comments
- **General help:** See `DOCUMENTATION_INDEX.md`

---

**Version:** 2.0 - Multi-Environment Edition  
**Status:** ✅ Production Ready  
**Supported Environments:** 4 (OPSSite, DevSite, Staging, Production)  
**Supported Test Types:** 3 (Smoke, Integration, Sanity)  

