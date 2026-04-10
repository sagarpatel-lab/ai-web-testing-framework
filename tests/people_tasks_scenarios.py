"""
Test Scenarios for People Application - Tasks Screen

Comprehensive test scenarios covering:
- Navigation and Tab Management
- Filter Functionality
- Create Task Operations
- Search Functionality
- Element Visibility and Consistency
- UI/UX Verification (Alignment, Font Sizes, Styling)
"""

from dataclasses import dataclass
from typing import Optional, List
from enum import Enum


class TabType(str, Enum):
    """Tab types in People Application"""
    MY_TASKS = "My Tasks"
    TEAM_TASKS = "Team Tasks"


class SubTabType(str, Enum):
    """Sub-tab types"""
    TODO = "Todo"
    COMPLETED = "Completed"
    PICKUP = "Pickup"


class FilterType(str, Enum):
    """Filter types available"""
    TASK = "Task"
    DUE_DATE = "Due Date"
    EMPLOYEE_LOCATION = "Employee Location"
    EMPLOYEE = "Employee"


class ActionType(str, Enum):
    """Task action types"""
    TAKE_ACTION = "Take Action"
    START = "Start"
    CONTINUE = "Continue"
    COMPLETE = "Complete"


@dataclass
class TaskScenario:
    """Test scenario for People Tasks screen"""
    id: str
    name: str
    description: str
    test_type: str  # smoke, ui, functionality, search, filter
    tab: str = TabType.MY_TASKS.value
    subtab: str = SubTabType.TODO.value
    action: Optional[str] = None
    expected_result: str = ""
    should_pass: bool = True


# ==================== SMOKE TEST SCENARIOS ====================

SMOKE_SCENARIOS = [
    TaskScenario(
        id="smoke_001",
        name="My Tasks Tab Visible",
        description="Verify 'My Tasks' tab is visible on screen",
        test_type="smoke",
        tab=TabType.MY_TASKS.value,
        expected_result="My Tasks tab is visible and accessible",
        should_pass=True,
    ),
    TaskScenario(
        id="smoke_002",
        name="Team Tasks Tab Visible",
        description="Verify 'Team Tasks' tab is visible on screen",
        test_type="smoke",
        tab=TabType.TEAM_TASKS.value,
        expected_result="Team Tasks tab is visible and accessible",
        should_pass=True,
    ),
    TaskScenario(
        id="smoke_003",
        name="Filter Button Visible",
        description="Verify Filter button is visible in UI",
        test_type="smoke",
        expected_result="Filter button is visible",
        should_pass=True,
    ),
    TaskScenario(
        id="smoke_004",
        name="Create Task Button Visible",
        description="Verify Create Task button is visible",
        test_type="smoke",
        expected_result="Create Task button is visible",
        should_pass=True,
    ),
    TaskScenario(
        id="smoke_005",
        name="Search Input Visible",
        description="Verify search input field is visible",
        test_type="smoke",
        expected_result="Search input is visible",
        should_pass=True,
    ),
    TaskScenario(
        id="smoke_006",
        name="Task Listing Visible",
        description="Verify task listing table is visible",
        test_type="smoke",
        expected_result="Task listing table is visible with data",
        should_pass=True,
    ),
]

# ==================== TAB MANAGEMENT SCENARIOS ====================

TAB_MANAGEMENT_SCENARIOS = [
    TaskScenario(
        id="tab_001",
        name="Switch to My Tasks Tab",
        description="Verify clicking My Tasks tab switches context",
        test_type="functionality",
        tab=TabType.MY_TASKS.value,
        expected_result="My Tasks tab is active and displays relevant content",
        should_pass=True,
    ),
    TaskScenario(
        id="tab_002",
        name="Switch to Team Tasks Tab",
        description="Verify clicking Team Tasks tab switches context",
        test_type="functionality",
        tab=TabType.TEAM_TASKS.value,
        expected_result="Team Tasks tab is active with different filters",
        should_pass=True,
    ),
    TaskScenario(
        id="tab_003",
        name="Todo Sub-Tab in My Tasks",
        description="Verify Todo sub-tab is visible in My Tasks",
        test_type="functionality",
        tab=TabType.MY_TASKS.value,
        subtab=SubTabType.TODO.value,
        expected_result="Todo tab is visible with count",
        should_pass=True,
    ),
    TaskScenario(
        id="tab_004",
        name="Completed Sub-Tab in My Tasks",
        description="Verify Completed sub-tab is visible in My Tasks",
        test_type="functionality",
        tab=TabType.MY_TASKS.value,
        subtab=SubTabType.COMPLETED.value,
        expected_result="Completed tab is visible with count",
        should_pass=True,
    ),
    TaskScenario(
        id="tab_005",
        name="Pickup Sub-Tab in My Tasks",
        description="Verify Pickup sub-tab is visible in My Tasks only",
        test_type="functionality",
        tab=TabType.MY_TASKS.value,
        subtab=SubTabType.PICKUP.value,
        expected_result="Pickup tab is visible in My Tasks",
        should_pass=True,
    ),
    TaskScenario(
        id="tab_006",
        name="Todo Sub-Tab in Team Tasks",
        description="Verify Todo sub-tab in Team Tasks",
        test_type="functionality",
        tab=TabType.TEAM_TASKS.value,
        subtab=SubTabType.TODO.value,
        expected_result="Todo tab is visible in Team Tasks",
        should_pass=True,
    ),
    TaskScenario(
        id="tab_007",
        name="Completed Sub-Tab in Team Tasks",
        description="Verify Completed sub-tab in Team Tasks",
        test_type="functionality",
        tab=TabType.TEAM_TASKS.value,
        subtab=SubTabType.COMPLETED.value,
        expected_result="Completed tab is visible in Team Tasks",
        should_pass=True,
    ),
    TaskScenario(
        id="tab_008",
        name="Pickup Tab Not in Team Tasks",
        description="Verify Pickup tab is not visible in Team Tasks",
        test_type="functionality",
        tab=TabType.TEAM_TASKS.value,
        expected_result="Pickup tab is NOT visible in Team Tasks",
        should_pass=True,
    ),
]

# ==================== FILTER FUNCTIONALITY SCENARIOS ====================

FILTER_SCENARIOS = [
    TaskScenario(
        id="filter_001",
        name="Open Filter Panel",
        description="Verify filter panel opens when Filter button clicked",
        test_type="functionality",
        action="open_filter",
        expected_result="Filter panel opens with available filters",
        should_pass=True,
    ),
    TaskScenario(
        id="filter_002",
        name="My Tasks Has Task Filter",
        description="Verify 'Task' filter is available in My Tasks",
        test_type="filter",
        tab=TabType.MY_TASKS.value,
        expected_result="Task filter dropdown is visible",
        should_pass=True,
    ),
    TaskScenario(
        id="filter_003",
        name="My Tasks Has Due Date Filter",
        description="Verify 'Due Date' filter is available in My Tasks",
        test_type="filter",
        tab=TabType.MY_TASKS.value,
        expected_result="Due Date filter field is visible",
        should_pass=True,
    ),
    TaskScenario(
        id="filter_004",
        name="My Tasks Has Employee Location Filter",
        description="Verify 'Employee Location' filter is available in My Tasks",
        test_type="filter",
        tab=TabType.MY_TASKS.value,
        expected_result="Employee Location filter is visible",
        should_pass=True,
    ),
    TaskScenario(
        id="filter_005",
        name="My Tasks Has Employee Filter",
        description="Verify 'Employee' filter is available in My Tasks",
        test_type="filter",
        tab=TabType.MY_TASKS.value,
        expected_result="Employee filter dropdown is visible",
        should_pass=True,
    ),
    TaskScenario(
        id="filter_006",
        name="Team Tasks Has Task Filter",
        description="Verify 'Task' filter is available in Team Tasks",
        test_type="filter",
        tab=TabType.TEAM_TASKS.value,
        expected_result="Task filter dropdown is visible",
        should_pass=True,
    ),
    TaskScenario(
        id="filter_007",
        name="Team Tasks Has Employee Filter",
        description="Verify 'Employee' filter is available in Team Tasks",
        test_type="filter",
        tab=TabType.TEAM_TASKS.value,
        expected_result="Employee filter dropdown is visible",
        should_pass=True,
    ),
    TaskScenario(
        id="filter_008",
        name="Team Tasks No Location Filter",
        description="Verify 'Employee Location' filter is NOT in Team Tasks",
        test_type="filter",
        tab=TabType.TEAM_TASKS.value,
        expected_result="Employee Location filter is NOT visible in Team Tasks",
        should_pass=True,
    ),
    TaskScenario(
        id="filter_009",
        name="Reset Filters",
        description="Verify Reset button clears all filters",
        test_type="functionality",
        action="reset_filters",
        expected_result="All filters are cleared",
        should_pass=True,
    ),
    TaskScenario(
        id="filter_010",
        name="Apply Filters",
        description="Verify Apply button applies selected filters",
        test_type="functionality",
        action="apply_filters",
        expected_result="Filters are applied and task list updates",
        should_pass=True,
    ),
]

# ==================== SEARCH FUNCTIONALITY SCENARIOS ====================

SEARCH_SCENARIOS = [
    TaskScenario(
        id="search_001",
        name="Search by Task Name",
        description="Search for a specific task by name",
        test_type="search",
        action="search",
        expected_result="Task with matching name is displayed",
        should_pass=True,
    ),
    TaskScenario(
        id="search_002",
        name="Search Empty Result",
        description="Search for non-existent task returns no results",
        test_type="search",
        action="search",
        expected_result="No tasks displayed or empty state shown",
        should_pass=True,
    ),
    TaskScenario(
        id="search_003",
        name="Clear Search",
        description="Clearing search shows all tasks again",
        test_type="search",
        action="clear_search",
        expected_result="All tasks are displayed again",
        should_pass=True,
    ),
    TaskScenario(
        id="search_004",
        name="Search Filters Results",
        description="Search results respect applied filters",
        test_type="search",
        action="search_with_filter",
        expected_result="Search respects filter criteria",
        should_pass=True,
    ),
]

# ==================== CREATE TASK SCENARIOS ====================

CREATE_TASK_SCENARIOS = [
    TaskScenario(
        id="create_001",
        name="Create Task Button Dropdown",
        description="Verify Create Task button shows dropdown options",
        test_type="functionality",
        action="click_create_task",
        expected_result="Dropdown shows 'Dev Plan' and 'General Task' options",
        should_pass=True,
    ),
    TaskScenario(
        id="create_002",
        name="Dev Plan Option Visible",
        description="Verify 'Dev Plan' option is visible in Create Task menu",
        test_type="functionality",
        action="verify_dev_plan_option",
        expected_result="Dev Plan option is available and clickable",
        should_pass=True,
    ),
    TaskScenario(
        id="create_003",
        name="General Task Option Visible",
        description="Verify 'General Task' option is visible in Create Task menu",
        test_type="functionality",
        action="verify_general_task_option",
        expected_result="General Task option is available and clickable",
        should_pass=True,
    ),
]

# ==================== UI/UX SCENARIOS ====================

UI_SCENARIOS = [
    TaskScenario(
        id="ui_001",
        name="Column Headers Visible",
        description="Verify all table column headers are visible (Task, Due Date, Assigned For, Actions)",
        test_type="ui",
        expected_result="All 4 column headers are visible and readable",
        should_pass=True,
    ),
    TaskScenario(
        id="ui_002",
        name="Tab Count Badges",
        description="Verify tab headers show count badges (e.g., Todo (92))",
        test_type="ui",
        expected_result="All tabs display item count",
        should_pass=True,
    ),
    TaskScenario(
        id="ui_003",
        name="Task Row Alignment",
        description="Verify task rows are properly aligned and spaced",
        test_type="ui",
        expected_result="All rows are aligned with consistent spacing",
        should_pass=True,
    ),
    TaskScenario(
        id="ui_004",
        name="Button Styling Consistency",
        description="Verify action buttons have consistent styling",
        test_type="ui",
        expected_result="All action buttons have matching font size and styling",
        should_pass=True,
    ),
    TaskScenario(
        id="ui_005",
        name="Tab Styling Consistency",
        description="Verify tab elements have consistent styling",
        test_type="ui",
        expected_result="All tabs have matching font and appearance",
        should_pass=True,
    ),
    TaskScenario(
        id="ui_006",
        name="Responsive Layout",
        description="Verify layout is responsive and elements don't overflow",
        test_type="ui",
        expected_result="All elements are properly contained without overflow",
        should_pass=True,
    ),
    TaskScenario(
        id="ui_007",
        name="Filter Panel Layout",
        description="Verify filter panel layout is clean and organized",
        test_type="ui",
        action="open_filter",
        expected_result="Filter options are organized with proper spacing",
        should_pass=True,
    ),
    TaskScenario(
        id="ui_008",
        name="Pagination Display",
        description="Verify pagination controls are visible and functional",
        test_type="ui",
        expected_result="Pagination info and controls are visible",
        should_pass=True,
    ),
]

# ==================== TASK LISTING SCENARIOS ====================

TASK_LISTING_SCENARIOS = [
    TaskScenario(
        id="listing_001",
        name="Tasks Load on Page Open",
        description="Verify tasks load when opening the screen",
        test_type="functionality",
        expected_result="Task list is populated with data",
        should_pass=True,
    ),
    TaskScenario(
        id="listing_002",
        name="Task Data Displayed Correctly",
        description="Verify all task columns display data correctly",
        test_type="functionality",
        expected_result="Task name, due date, assigned for all display",
        should_pass=True,
    ),
    TaskScenario(
        id="listing_003",
        name="Action Buttons Present",
        description="Verify action buttons are present for each task",
        test_type="functionality",
        expected_result="Each task row has appropriate action buttons",
        should_pass=True,
    ),
    TaskScenario(
        id="listing_004",
        name="Pagination Works",
        description="Verify pagination allows navigating through task pages",
        test_type="functionality",
        expected_result="Can navigate to different pages of tasks",
        should_pass=True,
    ),
    TaskScenario(
        id="listing_005",
        name="Page Size Selector Works",
        description="Verify page size selector changes items per page",
        test_type="functionality",
        expected_result="Changing page size updates task display",
        should_pass=True,
    ),
]

# ==================== SCENARIO COLLECTIONS ====================

# All scenarios by type
ALL_SCENARIOS = (
    SMOKE_SCENARIOS 
    + TAB_MANAGEMENT_SCENARIOS 
    + FILTER_SCENARIOS 
    + SEARCH_SCENARIOS 
    + CREATE_TASK_SCENARIOS 
    + UI_SCENARIOS 
    + TASK_LISTING_SCENARIOS
)

# Scenarios by test type
SMOKE_ONLY = SMOKE_SCENARIOS
FUNCTIONALITY_TESTS = TAB_MANAGEMENT_SCENARIOS + FILTER_SCENARIOS + TASK_LISTING_SCENARIOS
SEARCH_TESTS = SEARCH_SCENARIOS
CREATE_TASK_TESTS = CREATE_TASK_SCENARIOS
UI_TESTS = UI_SCENARIOS
COMPREHENSIVE_TESTS = ALL_SCENARIOS


def get_scenarios_by_type(test_type: str) -> List[TaskScenario]:
    """Get scenarios for a specific test type"""
    return [s for s in ALL_SCENARIOS if s.test_type == test_type]


def get_scenarios_for_tab(tab: str) -> List[TaskScenario]:
    """Get scenarios for a specific tab"""
    return [s for s in ALL_SCENARIOS if s.tab == tab or s.tab is None]


def get_scenarios_by_action(action: str) -> List[TaskScenario]:
    """Get scenarios for a specific action"""
    return [s for s in ALL_SCENARIOS if s.action == action]
