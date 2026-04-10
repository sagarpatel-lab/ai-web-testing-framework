# Quick Start Guide - Navigation Fix

## What Was Fixed
The navigation to the "People" application was staying on the Dashboard. The fix improves:
- Element detection with multiple selector strategies
- Wait times for dynamic content loading
- Error handling and diagnostic logging
- SPA (Single Page Application) detection

## Quick Test (1 minute)

Run this to verify navigation works:
```bash
python test_navigation_fix.py
```

**Expected Result:**
- Browser opens (visible)
- Logs in automatically
- Navigates to All Apps
- Clicks on People tile
- **URL changes to include "/people"**
- Browser stays open for 20 seconds
- You can see the People app page

**Success Indicators:**
- ✅ URL contains "people"
- ✅ Page shows task-related content
- ✅ No error messages in console

---

## Detailed Dashboard Debug (2 minutes)

If the quick test fails, run this to understand the dashboard structure:
```bash
python inspect_dashboard.py
```

**This will:**
1. Log in
2. Take screenshot of dashboard
3. Try 7 different ways to find "All Apps" button
4. Try 7 different ways to find "People" tile
5. Show what elements exist on the page
6. Keep browser open for 30 seconds for manual F12 inspection

**What to look for:**
- Check the screenshot (artifacts/dashboard_debug.png)
- In console output, see which selector methods found elements
- Look at actual button and tile locations in DevTools

---

## Inspect People App (2 minutes)

Once navigation works, run this to see what's on the People app page:
```bash
python inspect_people_app.py
```

**This will:**
1. Log in
2. Navigate to People app
3. Take screenshot
4. Show all tabs, buttons, input fields, tables found
5. Keep browser open for 30 seconds for inspection

**This helps us understand:**
- Where the "My Tasks" / "Team Tasks" tabs are
- What filters and buttons exist
- Table structure and column names

---

## Run Actual Tests

Once navigation is confirmed working:

```bash
# Run 6 smoke tests (fastest feedback)
python cli.py verify-people-tasks -e opssite -t smoke --report

# Or run all 44 tests
python cli.py verify-people-tasks -e opssite -t comprehensive --report
```

---

## Troubleshooting

### Browser doesn't open
- Check settings: `headless: bool = False` in config/settings.py
- Chromium needs to be installed for Playwright

### Still staying on Dashboard
- Run `inspect_dashboard.py` to see why click didn't work
- Check the console output for which selectors are finding elements
- Take screenshot (artifacts/dashboard_debug.png) and look at button locations

### Tests still failing
- Run `inspect_people_app.py` to see actual page structure
- Compare what the test expects vs. what actually exists
- Update selectors in Pages/people_tasks_page.py based on findings

---

## Script Outputs

### test_navigation_fix.py
- Logs to console
- Shows success/failure of navigation
- Browser stays open 20 seconds

### inspect_dashboard.py  
- Takes screenshot: `artifacts/dashboard_debug.png`
- Shows all button and tile information
- Tries clicking elements and reports results
- Browser stays open 30 seconds

### inspect_people_app.py
- Takes screenshot: `artifacts/people_app.png`
- Lists all tabs, buttons, inputs found
- Shows table structure
- Browser stays open 30 seconds

---

## Configuration
The navigation runs with:
- **headless=False** - Browser window visible
- **slow_motion_ms=1000** - 1 second delay between steps
- **navigation_timeout=60s** - Long timeout for slow connections

These settings make it easy to watch and debug the navigation process.

---

## Key Changes Made

File: `Pages/people_tasks_page.py` - `navigate_to_tasks()` method

**Improvements:**
1. ✅ Better "All Apps" button detection (5 selector variants)
2. ✅ Better "People" tile detection (7 selector variants)
3. ✅ Improved error handling with diagnostics
4. ✅ Better logging at each step
5. ✅ Handles SPA dynamic content loading
6. ✅ Fallback verification methods (check content if URL doesn't match)

---

## Next Steps

1. **Run** `python test_navigation_fix.py`
2. **Verify** it reaches People app successfully
3. **Run** `python cli.py verify-people-tasks -e opssite -t smoke --report`
4. **Check** test results in console and reports/
5. **If tests fail**, run `inspect_people_app.py` to see actual page structure
6. **Update** selectors as needed based on actual page structure

---

## Browser Stay Open Durations

The scripts keep the browser open so you can:
- Watch what happens step by step
- Manually inspect with F12 DevTools
- Screenshot specific elements
- Understand the page structure

| Script | Duration | Purpose |
|--------|----------|---------|
| test_navigation_fix.py | 20 sec | Watch navigation happen |
| inspect_dashboard.py | 30 sec | Inspect dashboard elements |
| inspect_people_app.py | 30 sec | Inspect People app page |

---

## Success Checklist

- [ ] Run `python test_navigation_fix.py`
- [ ] See "Successfully navigated to People app!" message
- [ ] URL in browser shows "/people"
- [ ] Run `python cli.py verify-people-tasks -e opssite -t smoke --report`
- [ ] See test results showing which passed/failed
- [ ] Update selectors if needed
- [ ] Run full test suite `python cli.py verify-people-tasks -e opssite`
- [ ] All 44 tests passing ✅

