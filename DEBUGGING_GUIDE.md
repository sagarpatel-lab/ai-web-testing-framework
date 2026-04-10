# Further Improvements Guide

## Why Tests Are Still Failing

The fundamental issue is that the page object selectors don't match the actual HTML structure of the People Tasks page. Even with resilient error handling, if elements have different CSS classes or text content than expected, the tests can't interact with them.

## How to Debug Selector Issues

### Step 1: Inspect the Real Page
When you run the tests, the browser window shows what's actually on the page. You need to:

1. Run tests in non-headless mode:
   ```bash
   # Edit config/settings.py: set headless = False
   ```

2. While tests run, open browser dev tools (F12)

3. Use Inspector to find actual element selectors:
   - Right-click element → Inspect
   - Note the class names, data attributes, aria labels
   - Record the actual selector patterns

### Step 2: Update Selectors in Page Object

Replace these selectors in `Pages/people_tasks_page.py`:

```python
# Old (doesn't work):
MY_TASKS_TAB = "[class*='tab'], [role='tab']"

# New (based on actual HTML):
MY_TASKS_TAB = "[data-testid='my-tasks-tab']"  # or actual class names
```

### Step 3: Verify with Browser

Test selectors directly in browser console:
```javascript
// In browser dev tools console:
document.querySelector("[data-testid='my-tasks-tab']")
// Should return the element, not null
```

## Common Selector Patterns

### Task Tabs
```python
# Try these selectors if current ones don't work:
"[data-testid='my-tasks']"
"[aria-label*='My Tasks']"
"[class*='MyTasks']"
".tab.my-tasks"
"li.nav-item:has-text('My Tasks')"
```

### Buttons
```python
# Filter button selectors to try:
"[data-testid='filter-button']"
"[aria-label*='Filter']"
"button[title='Filter']"
".filter-button"
"[class*='FilterIcon']"
```

### Search Input
```python
# Search selectors to try:
"[data-testid='task-search']"
"[placeholder*='Search']"
"[aria-label='Search']"
".search-input"
"input[type='search']"
```

### Task Table
```python
# Table selectors:
"[data-testid='tasks-table']"
".tasks-grid"
"[class*='TaskTable']"
".table-container"
```

## Quick Fix Checklist

- [ ] Inspect actual People Tasks page in browser
- [ ] Document real HTML structure
- [ ] Update selector constants at top of `TasksScreenPage`
- [ ] Test each selector in browser console
- [ ] Run smoke tests to verify
- [ ] Update remaining selectors
- [ ] Run comprehensive test suite
- [ ] Document any special behaviors

## Performance Optimization

If tests are timing out:

1. **Increase timeouts** in `config/settings.py`:
   ```python
   navigation_timeout_ms: int = 60000  # 60 seconds
   assertion_timeout_ms: int = 30000   # 30 seconds
   ```

2. **Add explicit waits** before interactions:
   ```python
   async def click_my_tasks_tab(self):
       await self.page.wait_for_selector(self.MY_TASKS_TAB, timeout=5000)
       # Then click
   ```

3. **Check for slow page loads**:
   ```python
   await self.page.wait_for_load_state("networkidle")
   ```

## Testing Strategy

1. **Start with smoke tests** (most critical):
   ```bash
   python cli.py verify-people-tasks -e opssite -t smoke --report
   ```

2. **Fix selectors one by one** - Don't try to fix all at once

3. **Verify each fix**:
   ```bash
   python cli.py verify-people-tasks -e opssite -t smoke --report
   ```

4. **Move to functionality tests**:
   ```bash
   python cli.py verify-people-tasks -e opssite -t functionality --report
   ```

## Recommended Page Object Improvements

### 1. Add Page State Tracking
```python
async def wait_for_page_load(self):
    """Wait for People Tasks page to fully load"""
    await self.page.wait_for_load_state("networkidle")
    await self.page.wait_for_selector(self.MY_TASKS_TAB)
```

### 2. Add Screenshot Debugging
```python
async def take_debug_screenshot(self, test_name):
    """Take screenshot for debugging"""
    import os
    os.makedirs("debug_screenshots", exist_ok=True)
    await self.page.screenshot(path=f"debug_screenshots/{test_name}.png")
```

### 3. Add Page Content Logging
```python
async def log_page_structure(self):
    """Log page HTML for debugging"""
    content = await self.page.content()
    with open("page_structure.html", "w") as f:
        f.write(content)
```

## Browser DevTools Tricks

### Find elements by role
```javascript
// In console:
document.querySelector("[role='tab']")  // Find first tab
document.querySelectorAll("[role='tab']")  // Find all tabs
document.querySelector("[role='button'][aria-label*='Filter']")
```

### Get computed styles
```javascript
const el = document.querySelector("[data-testid='my-tasks']");
window.getComputedStyle(el);  // See actual styling
```

### Check visibility
```javascript
const el = document.querySelector("[class*='tab']");
el.offsetParent !== null;  // Is it visible?
```

## Escalation Path

If selectors still don't work after inspection:

1. **Contact QA/Dev team** for page structure documentation
2. **Request data-testid attributes** be added to HTML
3. **Get page object maintenance** by actual page developers
4. **Consider visual testing** instead of element-based selectors

## Performance Testing

Once tests pass, add performance checks:

```python
async def measure_page_load_time(self):
    """Measure how long People Tasks takes to load"""
    start = time.time()
    await self.navigate_to_tasks()
    duration = time.time() - start
    logger.info(f"Page load time: {duration:.2f}s")
```

## References

- [Playwright Selectors Guide](https://playwright.dev/python/docs/selectors)
- [CSS Selectors](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_Selectors)
- [HTML Accessibility](https://developer.mozilla.org/en-US/docs/Web/Accessibility/ARIA)
- [Testing Best Practices](https://playwright.dev/python/docs/best-practices)
