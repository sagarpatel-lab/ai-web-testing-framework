# 🎯 People Application - Tasks Screen Testing Suite

## Overview

Comprehensive test suite for verifying the **People Application - Tasks Screen** functionality, including:
- Navigation and tab management
- Filter options and functionality  
- Create Task operations
- Search functionality
- UI/UX verification (alignment, fonts, styling consistency)

---

## 🌍 Test Environment

Navigate to: **Dashboard >> My Apps >> People >> Tasks**

---

## 📊 Test Coverage

### 1. **Smoke Tests** (6 scenarios - ~2 minutes)
Quick basic verification of all visible elements:
- My Tasks tab visibility
- Team Tasks tab visibility
- Filter button visibility
- Create Task button visibility
- Search input visibility
- Task listing visibility

### 2. **Tab Management Tests** (8 scenarios - ~3 minutes)
Verify tab navigation and sub-tabs:
- **My Tasks Tab:**
  - Todo sub-tab
  - Completed sub-tab
  - Pickup sub-tab

- **Team Tasks Tab:**
  - Todo sub-tab
  - Completed sub-tab
  - (Pickup NOT available)

### 3. **Filter Functionality Tests** (10 scenarios - ~5 minutes)
Verify filter options per tab:
- **My Tasks Filters:**
  - Task filter ✅
  - Due Date filter ✅
  - Employee Location filter ✅
  - Employee filter ✅

- **Team Tasks Filters:**
  - Task filter ✅
  - Employee filter ✅
  - (Location filter NOT available)

- **Filter Operations:**
  - Open filter panel
  - Reset filters
  - Apply filters

### 4. **Create Task Tests** (3 scenarios - ~1 minute)
Verify Create Task functionality:
- Create Task button dropdown
- Dev Plan option visibility
- General Task option visibility

### 5. **Search Tests** (4 scenarios - ~3 minutes)
Verify search functionality:
- Search by task name
- Search with no results
- Clear search
- Search respects filters

### 6. **Task Listing Tests** (5 scenarios - ~2 minutes)
Verify task list display:
- Tasks load on page open
- All columns display correctly
- Action buttons present
- Pagination functionality
- Page size selector

### 7. **UI/UX Tests** (8 scenarios - ~3 minutes)
Verify visual consistency:
- Column headers visible
- Tab count badges
- Row alignment
- Button styling consistency
- Tab styling consistency
- Responsive layout
- Filter panel layout
- Pagination display

---

## 🚀 Quick Start Commands

### Run Smoke Tests
```bash
python cli.py verify-people-tasks -e opssite --report
```

### Run All Tests with Full Report
```bash
python cli.py verify-people-tasks -e opssite -t comprehensive --report --verbose
```

### Run Specific Test Types

**Functionality Tests:**
```bash
python cli.py verify-people-tasks -e opssite -t functionality --report
```

**UI Tests:**
```bash
python cli.py verify-people-tasks -e opssite -t ui --report --verbose
```

**Search Tests:**
```bash
python cli.py verify-people-tasks -e opssite -t search --report
```

### Run on Different Environments

**DevSite:**
```bash
python cli.py verify-people-tasks -e devsite -t comprehensive --report
```

**Staging:**
```bash
python cli.py verify-people-tasks -e staging -t comprehensive --report
```

**Production:**
```bash
python cli.py verify-people-tasks -e production -t smoke --report
```

---

## 📋 Complete Command Reference

```bash
python cli.py verify-people-tasks [OPTIONS]

OPTIONS:
  -e, --environment [opssite|devsite|staging|production]
                                  Test environment (default: opssite)
  -t, --test-type [smoke|functionality|ui|search|comprehensive]
                                  Type of tests to run (default: smoke)
  --report                        Generate multi-format reports (HTML, JSON, PDF)
  -v, --verbose                   Show detailed test execution output
  --help                          Show help message
```

---

## 📊 Test Scenarios

### Smoke Tests (6 scenarios)
| ID | Name | Description |
|---|---|---|
| smoke_001 | My Tasks Tab Visible | Verify 'My Tasks' tab exists and is visible |
| smoke_002 | Team Tasks Tab Visible | Verify 'Team Tasks' tab exists and is visible |
| smoke_003 | Filter Button Visible | Verify Filter button is accessible |
| smoke_004 | Create Task Button Visible | Verify Create Task button is accessible |
| smoke_005 | Search Input Visible | Verify search field is accessible |
| smoke_006 | Task Listing Visible | Verify task list displays on screen |

### Tab Management Tests (8 scenarios)
| ID | Name | Test Type |
|---|---|---|
| tab_001 | Switch to My Tasks Tab | Navigate to My Tasks |
| tab_002 | Switch to Team Tasks Tab | Navigate to Team Tasks |
| tab_003 | Todo Sub-Tab in My Tasks | Click Todo in My Tasks |
| tab_004 | Completed Sub-Tab in My Tasks | Click Completed in My Tasks |
| tab_005 | Pickup Sub-Tab in My Tasks | Click Pickup in My Tasks |
| tab_006 | Todo Sub-Tab in Team Tasks | Click Todo in Team Tasks |
| tab_007 | Completed Sub-Tab in Team Tasks | Click Completed in Team Tasks |
| tab_008 | Pickup NOT in Team Tasks | Verify Pickup not shown in Team Tasks |

### Filter Tests (10 scenarios)
| ID | Name | Filter Type |
|---|---|---|
| filter_001 | Open Filter Panel | Core functionality |
| filter_002-005 | My Tasks Filters (Task, Due Date, Location, Employee) | My Tasks specific |
| filter_006-007 | Team Tasks Filters (Task, Employee) | Team Tasks specific |
| filter_008 | No Location Filter in Team Tasks | Verification |
| filter_009 | Reset Filters | Core functionality |
| filter_010 | Apply Filters | Core functionality |

### Search Tests (4 scenarios)
| ID | Name | Behavior |
|---|---|---|
| search_001 | Search by Task Name | Search finds matching tasks |
| search_002 | Search Empty Result | Search with no matches |
| search_003 | Clear Search | Restore all tasks after search |
| search_004 | Search with Filters | Search respects active filters |

### Create Task Tests (3 scenarios)
| ID | Name | Option |
|---|---|---|
| create_001 | Create Task Dropdown | Button shows menu |
| create_002 | Dev Plan Option | Available in dropdown |
| create_003 | General Task Option | Available in dropdown |

### Task Listing Tests (5 scenarios)
| ID | Name | Verification |
|---|---|---|
| listing_001 | Tasks Load | Data populates on open |
| listing_002 | Task Data Correct | All columns display |
| listing_003 | Action Buttons | Buttons present in rows |
| listing_004 | Pagination Works | Navigate between pages |
| listing_005 | Page Size Works | Change items per page |

### UI/UX Tests (8 scenarios)
| ID | Name | Check |
|---|---|---|
| ui_001 | Column Headers | All 4 headers visible |
| ui_002 | Tab Badges | Count badges display |
| ui_003 | Row Alignment | Consistent spacing |
| ui_004 | Button Styling | Font & styling match |
| ui_005 | Tab Styling | Consistent appearance |
| ui_006 | Responsive Layout | No overflow |
| ui_007 | Filter Layout | Organized panel |
| ui_008 | Pagination Display | Controls visible |

---

## 🔍 Expected Test Results

### Element Visibility Checklist

**My Tasks Tab:**
- ✅ Tab label visible
- ✅ Count badge (e.g., "My Tasks (92)")
- ✅ Todo sub-tab with count
- ✅ Completed sub-tab with count
- ✅ Pickup sub-tab with count

**Team Tasks Tab:**
- ✅ Tab label visible
- ✅ Count badge
- ✅ Todo sub-tab with count
- ✅ Completed sub-tab with count
- ❌ NO Pickup sub-tab

**Toolbar:**
- ✅ Filter button
- ✅ Create Task dropdown
- ✅ Search input with placeholder "Search by..."

**Task Listing:**
- ✅ Table with columns: Task, Due Date, Assigned For, Actions
- ✅ Task rows with data
- ✅ Action buttons (Take Action, Start, Continue, etc.)

**Pagination:**
- ✅ "Page X of Y" text
- ✅ Page size selector (25, 50, 75, 100)
- ✅ Previous/Next buttons

**Filters (My Tasks):**
- ✅ Task dropdown
- ✅ Due Date picker
- ✅ Employee Location selector
- ✅ Employee selector
- ✅ Reset button
- ✅ Apply button

**Filters (Team Tasks):**
- ✅ Task dropdown
- ✅ Employee selector
- ❌ NO Employee Location selector
- ✅ Reset button
- ✅ Apply button

---

## 📊 Report Generation

Each test run generates 3 report formats:

```
reports/
├── report_PEOPLE TASKS - SMOKE Test Suite_[date].html    # Interactive dashboard
├── report_PEOPLE TASKS - SMOKE Test Suite_[date].json    # Structured data
└── report_PEOPLE TASKS - SMOKE Test Suite_[date].pdf     # Printable report
```

Each report includes:
- All scenarios executed
- Pass/fail status per scenario
- Detailed timing metrics
- Error messages and stack traces
- Test environment info
- Screenshots (if available)

---

## 🎯 Common Test Workflows

### Pre-Release QA
```bash
# Run comprehensive tests on staging
python cli.py verify-people-tasks -e staging -t comprehensive --report --verbose

# Verify on production after deployment
python cli.py verify-people-tasks -e production -t smoke --report
```

### Daily Smoke Test
```bash
# Quick verification
python cli.py verify-people-tasks -e opssite --report
```

### Feature Development
```bash
# Test new UI features
python cli.py verify-people-tasks -e devsite -t ui --report --verbose

# Test new functionality
python cli.py verify-people-tasks -e devsite -t functionality --report --verbose
```

### Bug Verification
```bash
# Verify specific scenario
python cli.py verify-people-tasks -e opssite -t search --report --verbose
```

---

## 🔧 Page Object Methods

The `TasksScreenPage` class provides these methods:

### Navigation
- `navigate_to_tasks()` - Navigate to tasks screen
- `refresh_page()` - Reload the page

### Tabs
- `click_my_tasks_tab()` - Switch to My Tasks
- `click_team_tasks_tab()` - Switch to Team Tasks
- `click_todo_subtab()` - Click Todo sub-tab
- `click_completed_subtab()` - Click Completed sub-tab
- `click_pickup_subtab()` - Click Pickup sub-tab

### Filters
- `open_filter_panel()` - Open filter panel
- `close_filter_panel()` - Close filter panel
- `select_task_filter(task_type)` - Select task type
- `select_due_date_filter(date)` - Select due date
- `select_employee_location_filter(location)` - Select location
- `select_employee_filter(employee)` - Select employee
- `reset_filters()` - Clear all filters
- `apply_filters()` - Apply selected filters
- `verify_filters_for_current_tab()` - Get available filters

### Create Task
- `click_create_task_button()` - Open Create Task menu
- `select_dev_plan_option()` - Select Dev Plan
- `select_general_task_option()` - Select General Task

### Search
- `search_tasks(search_term)` - Search for tasks
- `clear_search()` - Clear search input

### Task Listing
- `get_visible_tasks()` - Get all visible task data
- `get_task_count()` - Count displayed tasks
- `click_task_action_button(task_name, action)` - Click action

### Pagination
- `get_pagination_info()` - Get pagination text
- `go_to_page(page_number)` - Navigate to page
- `set_page_size(size)` - Change items per page

### Assertions
- `assert_my_tasks_tab_visible()` - Verify My Tasks visible
- `assert_team_tasks_tab_visible()` - Verify Team Tasks visible
- `assert_filter_button_visible()` - Verify Filter button
- `assert_create_task_button_visible()` - Verify Create Task
- `assert_search_visible()` - Verify search input
- `assert_task_listing_visible()` - Verify task list
- `assert_column_headers_visible()` - Verify headers
- `verify_consistent_button_styling()` - Check button consistency
- `verify_table_row_alignment()` - Check row alignment
- `assert_no_visual_errors()` - Check for errors

---

## 📈 Test Statistics

### Total Scenarios: 44
- Smoke: 6
- Functionality: 8
- Filter: 10
- Create Task: 3
- Search: 4
- Task Listing: 5
- UI/UX: 8

### Expected Duration
- Smoke tests: ~2 minutes
- Full comprehensive: ~20 minutes
- UI tests: ~3 minutes

### Expected Pass Rate
- With all features working: **100%**
- If issues exist: < 100%

---

## ✅ Success Criteria

All tests pass when:
✅ All tabs are visible and clickable  
✅ All filters show for correct tabs  
✅ Filter buttons work (open/close/reset/apply)  
✅ Create Task menu shows both options  
✅ Search returns filtered results  
✅ Task list displays all data  
✅ Pagination works correctly  
✅ UI elements are aligned and consistent  

---

## 🐛 Troubleshooting

### Tests Won't Run
- Verify credentials in `.env`
- Ensure environment is accessible
- Check network connectivity

### Login Fails
- Verify username and password
- Check account is active
- Verify URL is correct

### Tests Fail
- Check if People app is available
- Verify Tasks screen is accessible
- Check browser console for errors
- Review error messages in test output

### UI Tests Fail
- Check browser zoom is 100%
- Ensure adequate viewport size
- Check for CSS/JS errors in console

---

## 📚 Related Documentation

- `Pages/people_tasks_page.py` - Page object implementation
- `tests/people_tasks_scenarios.py` - Test scenario definitions
- `tests/people_tasks_tests.py` - Test execution code

---

## 🎉 Status

**Status:** ✅ **Ready to Use**  
**Scenarios:** 44 comprehensive test cases  
**Environments:** All (OPSSite, DevSite, Staging, Production)  
**Reports:** Multi-format (HTML, JSON, PDF)  

---

**Version:** 1.0  
**Last Updated:** Today  
**Maintained By:** QA Team  

