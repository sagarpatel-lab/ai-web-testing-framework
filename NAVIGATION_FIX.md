# Navigation Fix Instructions

## What We See in Your Image

From your screenshot:
1. **Dashboard** with navigation at top: "My Task" | "My Apps" | **"All Apps"** (highlighted in red)
2. Below that, a grid of application tiles showing:
   - Knowledge, Purchasing, Book, Corrective Action, GiSMo, Task, Desk, Asset, Audit, **People** (highlighted), WOW, Notes
   - Quiz, Report, Admin, Master Knowledge

## Navigation Steps

### Step 1: Click "All Apps" Button ✅
- Location: Top navigation bar, next to "My Apps"
- Already visible in your image (red rectangle around it)
- This might already be the "All Apps" view

### Step 2: Click "People" Tile ✅
- Location: In the grid of application tiles
- It's the blue tile with a person icon (highlighted with red rectangle in image)
- Text below: "People"
- After clicking, should navigate to the People application

### Step 3: Wait for People App to Load
- People app should load
- Should see tabs like "My Tasks", "Team Tasks", etc.
- Or should see a menu to navigate to Tasks

## The Problem

The current code is **already trying to do this**, but:

1. **Navigation might be too fast** - Page hasn't fully loaded
2. **Selectors might be slightly wrong** - Exact text/class names differ
3. **After clicking People** - Need to wait longer for app to load
4. **People app might show different UI** - Might have different tabs/layout

## Solution

We need to:
1. ✅ Click "All Apps" button (already in code)
2. ✅ Click "People" tile (already in code)  
3. ⏳ **Add more waits** between navigation steps
4. ⏳ **Wait for URL to change** to people application
5. ⏳ **Wait for specific elements** to appear

## How to Debug

Run this command and **watch the browser**:

```bash
python inspect_people_page.py
```

This will:
1. Login
2. Take screenshot of Dashboard (artifacts/01_dashboard.png)
3. Navigate to People
4. Take screenshot of People app (artifacts/02_people.png)
5. Keep browser open for 30 seconds so you can inspect with F12
6. Show all found elements in console

## What to Look For

When the browser opens to the People app, check:

1. **What does the page look like?**
   - Does it have tabs? (My Tasks, Team Tasks)
   - Does it have a navigation menu?
   - What's the URL?

2. **Find "My Tasks" element**
   - Right-click on it → Inspect
   - Note the HTML tag
   - Note any class names
   - Note any data attributes

3. **Find "Team Tasks" element** (if exists)
   - Same inspection process

4. **Report back**:
   - URL of People app
   - How tabs are structured
   - Exact text of tabs
   - CSS classes/attributes

## Commands to Try

```bash
# Run inspection to see what People app looks like
python inspect_people_page.py

# Run smoke tests with visible browser
python test_smoke_quick.py

# Or use CLI
python cli.py verify-people-tasks -e opssite -t smoke --report
```

## Next Steps

1. Run `python inspect_people_page.py`
2. Watch what happens
3. Take notes on what you see
4. Report findings
5. I'll update selectors based on actual page structure
