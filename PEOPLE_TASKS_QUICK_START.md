# 🎯 People Tasks - Quick Reference

## One-Liner Examples

### Quick Smoke Test
```bash
python cli.py verify-people-tasks -e opssite --report
```

### Full Testing with Details
```bash
python cli.py verify-people-tasks -e opssite -t comprehensive --report --verbose
```

### Specific Test Types
```bash
# Functionality only
python cli.py verify-people-tasks -e opssite -t functionality --report

# UI/Styling only
python cli.py verify-people-tasks -e opssite -t ui --report --verbose

# Search only
python cli.py verify-people-tasks -e opssite -t search --report
```

### Different Environments
```bash
# DevSite
python cli.py verify-people-tasks -e devsite -t comprehensive --report

# Staging
python cli.py verify-people-tasks -e staging -t comprehensive --report

# Production
python cli.py verify-people-tasks -e production -t smoke --report
```

---

## What Gets Tested

| Category | Items | Count |
|---|---|---|
| **Visibility** | Tabs, buttons, search, listing | 6 |
| **Tab Management** | My Tasks, Team Tasks, sub-tabs | 8 |
| **Filters** | Task, Due Date, Location, Employee | 10 |
| **Create Task** | Dev Plan, General Task | 3 |
| **Search** | Search, clear, filters | 4 |
| **Task Listing** | Data, pagination, actions | 5 |
| **UI/UX** | Alignment, fonts, styling | 8 |
| **TOTAL** | | **44 scenarios** |

---

## Command Options

```
-e, --environment    opssite|devsite|staging|production  (default: opssite)
-t, --test-type      smoke|functionality|ui|search|comprehensive  (default: smoke)
--report             Generate HTML, JSON, PDF reports
-v, --verbose        Show detailed test execution
--help               Show all options
```

---

## Expected Elements on Screen

### My Tasks Tab
- ✅ Todo (count)
- ✅ Completed (count)
- ✅ Pickup (count)

### Team Tasks Tab
- ✅ Todo (count)
- ✅ Completed (count)
- ❌ NO Pickup

### Toolbar
- ✅ Search input
- ✅ Filter button
- ✅ Create Task button

### Task List
- ✅ Task column
- ✅ Due Date column
- ✅ Assigned For column
- ✅ Actions column

### Filters - My Tasks
- ✅ Task
- ✅ Due Date
- ✅ Employee Location
- ✅ Employee

### Filters - Team Tasks
- ✅ Task
- ✅ Employee
- ❌ NO Employee Location

### Create Task Menu
- ✅ Dev Plan
- ✅ General Task

---

## Reports Generated

```
reports/
├── report_PEOPLE TASKS - [TYPE] Test Suite_[timestamp].html
├── report_PEOPLE TASKS - [TYPE] Test Suite_[timestamp].json
└── report_PEOPLE TASKS - [TYPE] Test Suite_[timestamp].pdf
```

---

## Success = All Tests Pass ✅

- Tabs visible and clickable
- Sub-tabs work correctly
- Filters available per tab
- Create Task options available
- Search filters results
- Task list displays
- Pagination works
- UI properly aligned

---

## Example Workflows

### Daily Smoke Check
```bash
python cli.py verify-people-tasks -e opssite --report
```
Time: ~2 minutes

### Feature Testing
```bash
python cli.py verify-people-tasks -e devsite -t comprehensive --report --verbose
```
Time: ~20 minutes

### Pre-Release QA
```bash
python cli.py verify-people-tasks -e staging -t comprehensive --report --verbose
python cli.py verify-people-tasks -e production -t smoke --report
```
Time: ~25 minutes

### Bug Verification
```bash
python cli.py verify-people-tasks -e opssite -t [specific-type] --report --verbose
```
Time: ~5-10 minutes

---

## Help

```bash
python cli.py verify-people-tasks --help
```

---

**44 Comprehensive Test Scenarios Ready to Run!** 🚀
