# Multi-Environment Command Quick Reference

## 🚀 One-Liner Cheat Sheet

### OPSSite Tests
```bash
# Smoke only (default)
python cli.py verify-login-multi-env -e opssite --report

# Full smoke + integration
python cli.py verify-login-multi-env -e opssite -t smoke,integration --report --verbose
```

### DevSite Tests
```bash
# Smoke only
python cli.py verify-login-multi-env -e devsite -t smoke --report

# Full testing
python cli.py verify-login-multi-env -e devsite --report
```

### Staging Tests
```bash
# Quick smoke + sanity (default)
python cli.py verify-login-multi-env -e staging --report

# Verbose for visibility
python cli.py verify-login-multi-env -e staging --report --verbose
```

### Production Tests
```bash
# Safe - smoke + sanity only
python cli.py verify-login-multi-env -e production --report

# With detailed output
python cli.py verify-login-multi-env -e production --report --verbose
```

---

## 📋 Complete Syntax

```bash
python cli.py verify-login-multi-env [OPTIONS]

REQUIRED:
  -e, --environment [opssite|devsite|staging|production]

OPTIONAL:
  -t, --test-types TEXT     (smoke, integration, sanity - comma separated)
  --report                  (generate HTML, JSON, PDF)
  -v, --verbose             (show detailed progress)
  --help                    (show this help)
```

---

## 🌍 Environment Matrix

| Env | Command | Default Tests | Purpose |
|---|---|---|---|
| **OPSSite** | `-e opssite` | smoke,integration | Full dev testing |
| **DevSite** | `-e devsite` | smoke,integration | Full integration |
| **Staging** | `-e staging` | smoke,sanity | Pre-production |
| **Production** | `-e production` | smoke,sanity | Production verify |

---

## 🧪 Test Types

| Type | Duration | Tests | Use When |
|---|---|---|---|
| **smoke** | 30-40s | 4 basic | Quick check |
| **integration** | 60-90s | 9+ comprehensive | Full testing |
| **sanity** | 20-30s | 3 critical | Final verify |

---

## 💾 Configuration (.env)

Add credentials to `.env`:

```env
# OPSSite (currently configured)
OPSSITE_USERNAME=sagar
OPSSITE_PASSWORD=Test123!
OPSSITE_ACCESSID=4444

# Add others as you get them:
DEVSITE_USERNAME=
DEVSITE_PASSWORD=
DEVSITE_ACCESSID=

STAGING_USERNAME=
STAGING_PASSWORD=
STAGING_ACCESSID=

PRODUCTION_USERNAME=
PRODUCTION_PASSWORD=
PRODUCTION_ACCESSID=
```

---

## 📊 Output Examples

### Minimal Output
```bash
$ python cli.py verify-login-multi-env -e opssite --report
[Shows progress table and summary]
Reports generated:
  reports\report_OPSSITE...html
  reports\report_OPSSITE...json
  reports\report_OPSSITE...pdf
```

### Detailed Output
```bash
$ python cli.py verify-login-multi-env -e opssite --report --verbose
[Shows each scenario result as it completes]
✓ [1] positive_001 Expected: PASS → Actual: PASS (9234ms)
✓ [2] smoke_invalid_password Expected: FAIL → Actual: FAIL (4123ms)
...
[Shows final summary and reports]
```

---

## 🎯 Common Workflows

### Before Development Commit
```bash
python cli.py verify-login-multi-env -e opssite -t smoke,integration --report --verbose
```

### Pre-Production Check
```bash
python cli.py verify-login-multi-env -e staging --report
```

### Production Post-Deploy
```bash
python cli.py verify-login-multi-env -e production --report --verbose
```

### CI/CD Pipeline
```bash
# Run all environments
for env in opssite devsite staging production; do
    python cli.py verify-login-multi-env -e $env --report
    if [ $? -ne 0 ]; then exit 1; fi
done
```

---

## ✅ Verification Checklist

Before running tests:
- [ ] Environment URL accessible
- [ ] Credentials in `.env` correct
- [ ] Network/firewall allows access
- [ ] Browser settings OK (headless/headed)
- [ ] Reports directory exists (auto-created)

---

## 🔍 Troubleshooting

| Issue | Solution |
|---|---|
| "Unknown environment" | Check spelling: opssite, devsite, staging, production |
| "URL not configured" | Add ENVNAME_URL to .env |
| "Username not configured" | Add ENVNAME_USERNAME to .env |
| "No scenarios found" | Check test types are valid: smoke, integration, sanity |

---

## 📞 Need More Info?

```bash
# See detailed help
python cli.py verify-login-multi-env --help

# Read full guide
See: MULTI_ENVIRONMENT_GUIDE.md
```

---

## 🚀 That's It!

Pick your environment, select test type, run!

```bash
python cli.py verify-login-multi-env -e <env> -t <types> --report
```

Easy! 🎉
