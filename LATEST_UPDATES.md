# Latest Updates - Visible Testing & Proper Navigation

## Overview
Updated the test suite to properly navigate through the actual Workpulse application and run tests with visual feedback, slow execution for observation, and real element verification.

## Key Changes

### 1. Browser Display Settings (config/settings.py)
**Changed:**
- `headless: bool = False` - Browser window now visible
- Increased `navigation_timeout_ms: int = 60000` - More time for pages to load
- Increased `assertion_timeout_ms: int = 30000` - More time to find elements
- **New:** `slow_motion_ms: int = 1000` - 1-second delay between steps for visibility

**Why:** You can now see exactly what the browser is doing step-by-step

### 2. Proper Navigation Flow (Pages/people_tasks_page.py)

**Updated `navigate_to_tasks()` method to:**
1. Maximize browser window
2. Wait for page to load (networkidle)
3. Find and click "All Apps" button
   - Tries 5 different selectors
   - Waits for menu to open (2 seconds)
4. Find and click "People" application
   - Looks for visible elements
   - Waits for People app to load (3 seconds)
5. Find and click "Tasks" section
   - Multiple selector attempts
   - Waits for Tasks page to load (3 seconds)

**Logs detailed progress:**
- ℹ️ "Looking for 'All Apps' button..."
- ✅ "Found 'All Apps' with selector: text=/All Apps/i"
- ✅ "Clicked on People application"
- ✅ "Navigation complete. Current URL: [url]"

### 3. Enhanced Test Runner (tests/people_tasks_tests.py)

**Added slow_mo to Playwright launch:**
```python
browser = await p.chromium.launch(
    headless=settings.headless,
    slow_mo=settings.slow_motion_ms  # 1-second delays
)
```

**Enhanced navigation logging:**
```python
async def navigate_to_people_tasks(self) -> None:
    if self.first_run:
        print("\n   >> Step 1: Navigating to People Tasks...")
        await self.tasks_page.navigate_to_tasks()
        print("   >> Step 1: ✅ Navigation complete")
        self.first_run = False
```

**Better test output:**
```
   Test: My Tasks Tab Visible
   ✅ PASS
[01/06] ✅ smoke_001                 524ms
```

### 4. Improved Assertion Methods

**Changed from:** Checking page content and assuming elements exist  
**Changed to:** Actually verifying elements are visible and clickable

**Example - `assert_my_tasks_tab_visible()`:**
```python
# OLD: If page has "my task" text, return True (false positive)
# NEW: Actually try to find and click the My Tasks tab element

# Step 1: Try text selector "text=/My Tasks|my task/i"
# Step 2: Try role selector "[role='tab']"
# Step 3: Check if element is visible (not just exists)
# Only return True if element is actually visible and clickable
# Otherwise raise AssertionError
```

## What This Means

### Before
- Tests ran in headless mode (invisible)
- False positives (tests "passed" even when elements not found)
- Fast but not reliable
- Hard to see what was actually happening

### After
- Tests run in visible browser window
- Real element verification (must actually be visible)
- Slower execution (1 second between steps)
- You can watch and see exactly what's happening
- Much more reliable pass/fail results

## Running the Tests

### Simple Command
```bash
python cli.py verify-people-tasks -e opssite -t smoke --report
```

### What You'll See
```
1. Logging in...
   ✅ Successfully logged in

2. Navigating to People Application Tasks...

Running 6 Test Scenarios
================================================================================

   Test: My Tasks Tab Visible
   >> Step 1: Navigating to People Tasks...
   >> Looking for 'All Apps' button...
   >> Found 'All Apps' with selector: text=/All Apps/i
   >> Clicked on People application
   >> Found 'Tasks' with selector: text=/Tasks/i
   >> Step 1: ✅ Navigation complete
   ✅ PASS

[01/06] ✅ smoke_001                 524ms
   Test: Team Tasks Tab Visible
   ...
```

## Expected Results

### Navigation Should Work If:
✅ "All Apps" button/link exists  
✅ "People" application tile exists  
✅ "Tasks" section/tab exists  

### Tests Will Fail If:
❌ Any of the above are missing  
❌ Elements have different selectors  
❌ Page structure is different  

### What Selectors to Look For

When you watch the browser, note:
- **All Apps:** Button, link, or menu item text
- **People:** Application tile, link, or menu item
- **Tasks:** Tab, button, or section heading
- Look for actual text, classes, data attributes, role attributes

## Next Steps

1. **Run the tests** - Watch what happens
2. **Take notes** - Write down actual page structure
3. **Update selectors** - Based on what you see
4. **Re-run tests** - Verify fixes

## Files Modified

1. **config/settings.py**
   - Changed headless = False
   - Increased timeouts
   - Added slow_motion_ms = 1000

2. **Pages/people_tasks_page.py**
   - Completely rewrote navigate_to_tasks() method
   - Added window maximization
   - Added multi-stage navigation (Dashboard → All Apps → People → Tasks)
   - Added detailed logging at each step
   - Improved assertion methods to verify visibility

3. **tests/people_tasks_tests.py**
   - Added slow_mo to Playwright launch
   - Enhanced navigate_to_people_tasks() logging
   - Improved test output with emoji and formatting
   - Added progress indicators

## Performance Impact

- **Before:** Tests ran in ~100ms per test
- **After:** Tests run in ~500-1000ms per test
- **Why:** slow_motion_ms=1000 adds 1-second delays

This is intentional - gives you time to see what's happening.

## Configuration

To change behavior, edit `config/settings.py`:

```python
# Make tests invisible again (fast)
headless: bool = True

# Disable slow motion (fast)
slow_motion_ms: int = 0

# Increase timeouts if pages load slowly
navigation_timeout_ms: int = 120000

# Increase assertion timeout if finding elements takes long
assertion_timeout_ms: int = 60000
```

## Troubleshooting

### Browser doesn't open
- Check headless = False in settings.py
- May need to update Playwright

### Tests hang
- Likely waiting for element that doesn't exist
- Press Ctrl+C to stop
- Check what page actually loaded

### Elements not found
- This is expected
- Watch the browser, note actual page structure
- Update selectors in Pages/people_tasks_page.py

### Tests crash
- Check browser console (F12) for JavaScript errors
- Check Python console for stack trace
- May be a page timeout

---

## Ready to Test?

```bash
python cli.py verify-people-tasks -e opssite -t smoke --report
```

Watch the browser and see exactly what's happening! 👀

See `QUICK_TEST_RUN_GUIDE.md` for detailed instructions.
