# Instructions for Running Updated Tests

## Summary of Changes

1. **Browser Display** - Tests now run in maximized window (headless=False)
2. **Slow Motion** - Added 1-second delays between steps for visibility
3. **Proper Navigation** - Now navigates: Dashboard → All Apps → People → Tasks
4. **Better Logging** - Shows detailed step-by-step progress
5. **Real Element Verification** - Actually verifies elements exist and are visible

## How to Run

### Quick Start - Run Smoke Tests
```bash
python cli.py verify-people-tasks -e opssite -t smoke --report
```

**What to expect:**
- Browser window opens and maximizes
- You'll see the login process
- Browser navigates to Dashboard
- Looks for "All Apps" button/link
- Clicks on "People" application
- Navigates to "Tasks" section
- Tests run slowly (1 second between steps) so you can see what's happening
- Results printed to console with ✅ (pass) or ❌ (fail)
- Report generated in `reports/` directory

### Run All Tests (Comprehensive)
```bash
python cli.py verify-people-tasks -e opssite -t comprehensive --report
```

### Run on Different Environment
```bash
python cli.py verify-people-tasks -e devsite -t smoke --report
```

## What You'll See

### Step-by-Step Progress
```
1. Logging in...
   >> Step 1: Navigating to People Tasks...
      Looking for 'All Apps' button...
      Looking for 'People' tile/application...
      Looking for 'Tasks' section...
   >> Step 1: ✅ Navigation complete

2. Navigating to People Application Tasks...

================================================================================
Running 6 Test Scenarios
================================================================================

   Test: My Tasks Tab Visible
   >> Step 1: Navigating to People Tasks...
   >> Step 1: ✅ Navigation complete

   ❌ FAIL: My Tasks tab is not visible

[01/06] ❌ smoke_001               524ms
```

### Console Output Indicators
- ✅ = Test passed / Step succeeded
- ❌ = Test failed / Element not found
- ⚠️ = Warning / Element found but not visible
- ➜ = Information / Debug info

## Understanding Results

### If Most Tests Fail with "not visible"
**Possible Causes:**
1. Navigation didn't complete - check if you see all the steps
2. Elements have different selectors than expected
3. Page structure is different from assumptions

**Solution:**
- Watch the browser while tests run
- Note the actual page structure you see
- Report what elements you actually see vs. expected

### If Tests Hang
- Browser might be waiting for an element that doesn't exist
- Default timeouts are 60 seconds for navigation, 30 seconds for assertions
- Try canceling (Ctrl+C) and checking what page actually loaded

## Inspecting Elements While Tests Run

1. Tests run slowly (1 second between steps), giving you time to inspect
2. While tests are running, open Browser DevTools (F12)
3. Use Inspector to find actual selectors
4. Take notes on:
   - Button/tab text content
   - CSS class names
   - data-testid attributes
   - role attributes

## Debugging Tips

### See What's On the Page
The navigate_to_tasks() method tries multiple selectors:
- `text=/All Apps/i` - Find "All Apps" button/link
- `button:has-text(/All Apps/)` - Find button with All Apps text
- `[data-testid='all-apps']` - Find element with data-testid
- `a:has-text(/All Apps/)` - Find link with All Apps text
- `[class*='all-apps']` - Find element with class containing "all-apps"

If none of these work, you need to inspect the real page and update the selectors.

### Check Logs
Look for messages like:
- ✅ "Found 'All Apps' with selector: text=/All Apps/i"
- ⚠️ "'All Apps' not found with standard selectors"
- ❌ "Exception: Timeout waiting for element"

## Recommended Next Steps

1. **Run smoke tests** to see what happens
2. **Watch the browser** - note what elements you see
3. **Take screenshots** or write down the actual page structure
4. **Update selectors** in `Pages/people_tasks_page.py` based on what you see
5. **Re-run tests** to verify fixes

## Files to Know

- `Pages/people_tasks_page.py` - Page object with selectors
- `tests/people_tasks_tests.py` - Test execution engine
- `config/settings.py` - Configuration (headless=False, slow_motion_ms=1000)
- `cli.py` - Command-line interface

## Performance Notes

- Tests will run SLOWLY due to slow_motion_ms=1000
- This is intentional - gives you time to see what's happening
- Can disable slow motion later once selectors are verified
- Each test takes ~5-10 seconds instead of 1-2 seconds

## If You Hit Issues

### "Module not found"
```bash
pip install -r requirements.txt
```

### "Can't find element"
- This is EXPECTED - most selectors need updating
- Watch the browser and note the actual page structure
- Update the selectors based on what you see

### "Browser crashes"
- Check that browser path is correct
- May need to update Playwright: `pip install --upgrade playwright`

### "Timeout waiting"
- Increase timeouts in `config/settings.py` if needed
- Current: navigation_timeout_ms = 60000, assertion_timeout_ms = 30000

## Success Indicators

✅ You'll know it's working when you see:
- Browser opens and maximizes
- Login happens
- Browser navigates to a People application
- You see task lists/tabs
- Tests run and either pass or fail with clear error messages

⚠️ Expected for now:
- Most tests fail with "element not found"
- This is normal - selectors need to be updated for real page
- This is exactly what we're testing for!

---

Ready to test? Run:
```bash
python cli.py verify-people-tasks -e opssite -t smoke --report
```

Watch the browser and let me know what you see! 👀
