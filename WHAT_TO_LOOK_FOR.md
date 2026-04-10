# What to Look For When Running Tests

## The Complete Flow

### Step 1: Login (Automatic)
```
1. Logging in...
   ✅ Successfully logged in
```
**What you see in browser:**
- Login form appears
- Username/password filled in automatically
- "Login" button clicked
- Page redirects to Dashboard

### Step 2: Navigation to People Tasks (Detailed Steps)
```
2. Navigating to People Application Tasks...

   >> Step 1: Navigating to People Tasks...
      ℹ️ Looking for 'All Apps' button...
      ✅ Found 'All Apps' with selector: text=/All Apps/i

      ℹ️ Looking for 'People' tile/application...
      ✅ Found 'People' with selector: text=/People/i
      ✅ Clicked on People application

      ℹ️ Looking for 'Tasks' section...
      ✅ Found 'Tasks' with selector: text=/Tasks/i
      ✅ Clicked on Tasks

   >> Step 1: ✅ Navigation complete
```

**What you see in browser:**
- After login, you're on Dashboard
- You see navigation elements (menu, sidebar, or navigation bar)
- "All Apps" button or link is visible
- Click opens a menu or page showing applications
- "People" tile/link is visible
- Click opens People application
- "Tasks" section/tab is visible  
- Click opens Tasks page with task lists

### Step 3: Test Execution
```
   Test: My Tasks Tab Visible
   ✅ PASS

   Test: Team Tasks Tab Visible
   ❌ FAIL: Team Tasks tab is not visible

[01/06] ✅ smoke_001                 524ms
[02/06] ❌ smoke_002                 1200ms
```

**What you see in browser:**
- Still on the Tasks page
- Browser pauses briefly between tests (slow_motion delays)
- Tests look for specific elements (tabs, buttons, lists)

---

## Expected Behaviors

### ✅ Best Case Scenario
```
Navigation:
✅ Found 'All Apps' with selector
✅ Clicked on People application
✅ Found 'Tasks' with selector
✅ Navigation complete

Tests:
✅ PASS - My Tasks Tab Visible
✅ PASS - Team Tasks Tab Visible
✅ PASS - Filter Button Visible
✅ PASS - Create Task Button Visible
✅ PASS - Search Input Visible
✅ PASS - Task Listing Visible

Result: 6/6 tests passing! 100% ✅
```

### ⚠️ Partially Working
```
Navigation:
ℹ️ 'All Apps' not found with standard selectors
✅ Found 'People' with alternate selector
✅ Navigation complete

Tests:
✅ PASS - My Tasks Tab Visible
❌ FAIL - Team Tasks tab is not visible
✅ PASS - Filter Button Visible
❌ FAIL - Create Task Button is not visible
✅ PASS - Search Input Visible
✅ PASS - Task Listing Visible

Result: 4/6 tests passing, 2 failing
```

### ❌ Worst Case Scenario
```
Navigation:
ℹ️ Looking for 'All Apps' button...
⚠️ 'All Apps' not found with standard selectors
⚠️ 'People' app not found with standard selectors
⚠️ Navigation error: Could not find required elements
Exception: Navigation failed

Tests:
All 6 tests FAIL - Unable to navigate to correct page

Result: 0/6 tests passing - Navigation failed
```

---

## When Elements Are Not Found

### Message: "My Tasks tab is not visible"
**Means:** Could not find an element matching the My Tasks tab selector

**Action:**
1. Look at the actual page in the browser
2. Find where "My Tasks" actually is
3. Check if it's:
   - A tab at the top of the page?
   - A button in a navigation bar?
   - A link in a sidebar?
4. Right-click on it → Inspect
5. Note the:
   - Text content
   - CSS classes
   - data attributes
   - HTML tag (button, a, div, span, etc.)
6. Update the selector in `Pages/people_tasks_page.py`

### Example
**If you see this in browser:**
```html
<button class="tab-button my-tasks-tab">My Tasks</button>
```

**Current selector that might fail:**
```python
text=/My Tasks|my tasks/i
```

**Better selector to try:**
```python
[class*='my-tasks-tab']
# or
button.my-tasks-tab
# or  
[data-testid='my-tasks']
```

---

## Reading the Test Output

### Output Format
```
[01/06] ✅ smoke_001                 524ms
[ID]   STATUS  TEST_ID              DURATION
```

### Status Indicators
- ✅ = Test PASSED (element found and verified)
- ❌ = Test FAILED (element not found or not visible)
- ⚠️ = WARNING (element exists but issue detected)

### Test ID Format
- `smoke_001` = Smoke test #1
- `smoke_002` = Smoke test #2
- `tab_001` = Tab management test #1
- `filter_002` = Filter test #2
- etc.

### Duration
- < 500ms = Fast (normal)
- 500ms - 2000ms = Slow (might be waiting for element)
- > 2000ms = Very slow (probably timeout happening)

---

## Console Messages Explained

### ✅ Green Check Messages
```
✅ Successfully logged in
✅ Found 'All Apps' with selector: text=/All Apps/i
✅ Verified: My Tasks tab is visible and clickable
✅ PASS
```
**Meaning:** This part worked correctly

### ℹ️ Blue Info Messages
```
ℹ️ Checking for My Tasks tab...
ℹ️ Looking for 'All Apps' button...
ℹ️ Navigation complete. Current URL: ...
```
**Meaning:** Informational - action in progress

### ⚠️ Yellow Warning Messages
```
⚠️ 'My Tasks' text found in page but element not clickable
⚠️ 'All Apps' not found with standard selectors
⚠️ Found tabs but none with 'My' text
```
**Meaning:** Something is present but not quite right

### ❌ Red Error Messages
```
❌ My Tasks tab NOT found on page
❌ Filter button is not visible  
❌ FAIL: Team Tasks tab is not visible
```
**Meaning:** Element not found or not working

---

## What to Do With Each Result

### All Tests Pass (✅)
Congrats! Everything is working!

**Next:**
- Run tests on other environments (DevSite, Staging, Production)
- Set up CI/CD integration
- Monitor for future changes

### Some Tests Pass (⚠️)
Some elements are found correctly, others aren't.

**Next:**
1. Note which tests fail
2. Watch the browser during those tests
3. Inspect the actual elements
4. Update selectors for failing tests
5. Re-run and verify

### No Tests Pass (❌)
Something fundamental is wrong.

**Likely causes:**
1. Navigation failed (can't reach People Tasks page)
2. Page structure completely different
3. Application changed significantly

**Troubleshooting:**
1. Check login works
2. Manually verify you can reach People > Tasks in browser
3. Compare expected vs. actual page structure
4. May need complete rewrite of selectors

---

## Detailed Inspection Guide

### While Test is Running
1. Open Browser DevTools (F12)
2. Click the Inspector tool (∔)
3. Hover over elements on the page
4. Right-click element → Inspect to see HTML

### Look For These Things
```html
<!-- Text content -->
<button>My Tasks</button>

<!-- CSS Class -->
<button class="tab my-tasks-active">My Tasks</button>

<!-- Data Attribute (most reliable) -->
<button data-testid="my-tasks-tab">My Tasks</button>

<!-- Role Attribute -->
<div role="tab">My Tasks</div>

<!-- ARIA Label -->
<button aria-label="My Tasks Tab">My Tasks</button>

<!-- ID Attribute -->
<button id="my-tasks-btn">My Tasks</button>
```

### Best Selectors (in order of preference)
1. `data-testid` attribute - Most stable
2. Unique class name - Generally stable  
3. Unique ID - Stable
4. Role attribute - More flexible
5. Exact text match - Fragile (text changes break selector)
6. Parent/child relationships - Complex but reliable

---

## Common Patterns You'll See

### Navigation Flow
```
Dashboard
  ↓
All Apps (menu opens)
  ↓
People (application)
  ↓
Tasks (page loads)
```

### Typical Page Structure
```
[All Apps ▼]                    ← Click here

People Application
├── [My Tasks]  [Team Tasks]    ← These are tabs
├── Filter | Search             ← These are controls
└── Task List                   ← This is the content
    ├── [Task 1] [Actions]
    ├── [Task 2] [Actions]
    └── [Task 3] [Actions]
```

### Element Verification
```
Element Found?
  ├─ YES
  │  ├─ Is it visible?
  │  │  ├─ YES → Test PASSES ✅
  │  │  └─ NO → Element hidden, Test FAILS ❌
  │  └─ Can you click it?
  │     ├─ YES → Test PASSES ✅
  │     └─ NO → Element disabled, Test FAILS ❌
  └─ NO → Element not found, Test FAILS ❌
```

---

## Taking Notes

### Create a Document
As you watch the browser, write down:

```
═══════════════════════════════════════════════════════════

NAVIGATION OBSERVATIONS

All Apps Button/Link:
- Location: [Top right / Side menu / etc]
- Actual Text: "All Apps" / "Applications" / other
- Element Type: button / link / div
- CSS Classes: [class1 class2 class3]
- Data Attributes: data-testid="[value]"
- Role: [role value]

People Application:
- Location: [In menu / As tile / etc]
- Actual Text: "People" / "People App" / other
- Element Type: [button / link / div]
- How to find it: [selector information]

Tasks Section:
- Location: [As tab / As button / As menu item]
- Actual Text: "Tasks" / "My Tasks" / other
- Element Type: [button / tab / link]
- How to find it: [selector information]

═══════════════════════════════════════════════════════════

TEST OBSERVATIONS

My Tasks Tab:
- Actual Text: "My Tasks" / "My Task List" / other
- CSS Classes: [list classes]
- Located at: [location on page]
- How to find: [best selector]

Team Tasks Tab:
- Similar information...

Filter Button:
- Similar information...

═══════════════════════════════════════════════════════════
```

---

## Next Action

1. **Run the tests**
   ```bash
   python cli.py verify-people-tasks -e opssite -t smoke --report
   ```

2. **Watch the browser window**
   - Don't look away
   - Note each step

3. **Take screenshots**
   - Before test starts
   - After navigation
   - Any errors that occur

4. **Document observations**
   - What elements you see
   - Where they're located
   - Their actual text/classes

5. **Report back with**
   - How many tests passed
   - Which tests failed
   - Actual page structure you observed
   - Screenshots if possible

---

Ready? Let's go! 🚀

```bash
python cli.py verify-people-tasks -e opssite -t smoke --report
```

Watch carefully and report what you see! 👀
