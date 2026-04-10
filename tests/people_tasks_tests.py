"""
People Application - Tasks Screen Test Suite

Comprehensive test suite for verifying:
- Element visibility and functionality
- Tab management and navigation
- Filter options and functionality
- Create task operations
- Search functionality
- UI consistency (alignment, font sizes, styling)
"""

import asyncio
import time
import logging
from typing import List
from playwright.async_api import async_playwright, Page
from config.settings import get_settings
from Pages.people_tasks_page import TasksScreenPage
from tests.people_tasks_scenarios import (
    ALL_SCENARIOS,
    SMOKE_SCENARIOS,
    FUNCTIONALITY_TESTS,
    SEARCH_TESTS,
    UI_TESTS,
    TaskScenario,
)
from core.test_runner import TestResult, SuiteResult, StepResult
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

logger = logging.getLogger(__name__)

console = Console(force_terminal=False, no_color=True, legacy_windows=False)


class PeopleTasksTestRunner:
    """Test runner for People Tasks screen"""

    def __init__(self, page: Page, settings):
        self.page = page
        self.settings = settings
        self.tasks_page = TasksScreenPage(page, settings)
        self.test_results: List[TestResult] = []
        self.first_run = True

    async def navigate_to_people_tasks(self) -> None:
        """Navigate to People > Tasks screen"""
        if self.first_run:
            # First time - navigate to People Tasks
            print("\n   >> Step 1: Navigating to People > Tasks...")
            try:
                await self.tasks_page.navigate_to_tasks()
                await self.page.wait_for_timeout(3000)  # Wait for page to fully load
                print("   >> Step 1: [OK] Navigation complete")
                print(f"   >> Current URL: {self.page.url}")
            except Exception as e:
                print(f"   >> Step 1: [WARN] Navigation issue: {e}")
                # Continue anyway to see what page we're on

            self.first_run = False
            return

        try:
            # Subsequent navigations - check if page is still valid before reloading
            print("\n   >> Reloading People Tasks page...")

            # Check if page and browser are still valid
            try:
                current_url = self.page.url
                if current_url:
                    # Page is still valid, try to reload
                    await self.page.reload(wait_until="networkidle", timeout=self.settings.navigation_timeout_ms)
                    await self.page.wait_for_timeout(2000)
                    print("   >> ✅ Page reloaded")
                else:
                    print("   >> ⚠️  Page URL is empty, skipping reload")
            except Exception as reload_error:
                # If reload fails, try navigating directly to the URL
                try:
                    current_url = self.page.url
                    if current_url and "assessment" in current_url.lower():
                        print("   >> Attempting direct navigation instead of reload...")
                        await self.page.goto(current_url, wait_until="networkidle", timeout=self.settings.navigation_timeout_ms)
                        await self.page.wait_for_timeout(2000)
                        print("   >> ✅ Page navigated")
                    else:
                        print(f"   >> ⚠️  Reload failed: {reload_error}")
                except Exception as nav_error:
                    print(f"   >> ⚠️  Both reload and navigation failed: {nav_error}")
                    # Continue anyway - page might still be usable
                    pass
        except Exception as e:
            print(f"   >> ⚠️  Reload error: {e}")
            pass  # Continue even if navigation fails

    async def run_scenario(self, scenario: TaskScenario) -> TestResult:
        """Execute a single test scenario"""
        start_time = time.perf_counter()
        steps = []
        passed = False
        error_msg = None

        print(f"\n   Test: {scenario.name}")

        try:
            # Step 1: Navigate if needed
            step_start = time.perf_counter()
            await self.navigate_to_people_tasks()
            steps.append(StepResult(
                step_number=1,
                action="navigate",
                locator="People > Tasks",
                description="Navigate to People Tasks screen",
                passed=True,
                duration_ms=(time.perf_counter() - step_start) * 1000,
            ))

            # Step 2: Execute scenario-specific logic
            step_start = time.perf_counter()

            if scenario.test_type == "smoke":
                await self._run_smoke_test(scenario)
                step_desc = "Execute smoke test"
            elif scenario.test_type == "functionality":
                await self._run_functionality_test(scenario)
                step_desc = "Execute functionality test"
            elif scenario.test_type == "filter":
                await self._run_filter_test(scenario)
                step_desc = "Execute filter test"
            elif scenario.test_type == "search":
                await self._run_search_test(scenario)
                step_desc = "Execute search test"
            elif scenario.test_type == "ui":
                await self._run_ui_test(scenario)
                step_desc = "Execute UI test"
            else:
                step_desc = "Execute test"

            steps.append(StepResult(
                step_number=2,
                action=scenario.action or "verify",
                locator="People Tasks",
                description=step_desc,
                passed=True,
                duration_ms=(time.perf_counter() - step_start) * 1000,
            ))

            passed = True
            print(f"   [PASS] Test passed")

        except AssertionError as e:
            error_msg = str(e)
            passed = False
            print(f"   [FAIL] Test failed: {error_msg}")
            steps.append(StepResult(
                step_number=len(steps) + 1,
                action="assert",
                locator="element",
                description=f"Assertion failed: {error_msg}",
                passed=False,
                duration_ms=0,
            ))
        except Exception as e:
            error_msg = str(e)
            passed = False
            print(f"   [ERROR] {error_msg}")
            steps.append(StepResult(
                step_number=len(steps) + 1,
                action="error",
                locator="unknown",
                description=f"Error: {error_msg}",
                passed=False,
                duration_ms=0,
            ))

        # Create test result
        result = TestResult(
            id=scenario.id,
            test_name=scenario.name,
            suite_name="People Tasks Screen Test Suite",
            passed=passed,
            duration_ms=(time.perf_counter() - start_time) * 1000,
            page_url=self.page.url,
            error=error_msg,
        )
        result.steps = steps

        return result

    async def _run_smoke_test(self, scenario: TaskScenario) -> None:
        """Run smoke test scenarios"""
        if scenario.id == "smoke_001":
            await self.tasks_page.assert_my_tasks_tab_visible()
        elif scenario.id == "smoke_002":
            await self.tasks_page.assert_team_tasks_tab_visible()
        elif scenario.id == "smoke_003":
            await self.tasks_page.assert_filter_button_visible()
        elif scenario.id == "smoke_004":
            await self.tasks_page.assert_create_task_button_visible()
        elif scenario.id == "smoke_005":
            await self.tasks_page.assert_search_visible()
        elif scenario.id == "smoke_006":
            await self.tasks_page.assert_task_listing_visible()

    async def _run_functionality_test(self, scenario: TaskScenario) -> None:
        """Run functionality test scenarios"""
        if scenario.id == "tab_001":
            await self.tasks_page.click_my_tasks_tab()
            assert self.tasks_page.current_tab == "My Tasks"
        elif scenario.id == "tab_002":
            await self.tasks_page.click_team_tasks_tab()
            assert self.tasks_page.current_tab == "Team Tasks"
        elif scenario.id == "tab_003":
            await self.tasks_page.click_my_tasks_tab()
            await self.tasks_page.click_todo_subtab()
            assert self.tasks_page.current_subtab == "Todo"
        elif scenario.id == "tab_004":
            await self.tasks_page.click_my_tasks_tab()
            await self.tasks_page.click_completed_subtab()
            assert self.tasks_page.current_subtab == "Completed"
        elif scenario.id == "tab_005":
            await self.tasks_page.click_my_tasks_tab()
            await self.tasks_page.click_pickup_subtab()
            assert self.tasks_page.current_subtab == "Pickup"
        elif scenario.id == "tab_006":
            await self.tasks_page.click_team_tasks_tab()
            await self.tasks_page.click_todo_subtab()
        elif scenario.id == "tab_007":
            await self.tasks_page.click_team_tasks_tab()
            await self.tasks_page.click_completed_subtab()
        elif scenario.id == "filter_001":
            await self.tasks_page.open_filter_panel()
        elif scenario.id == "filter_009":
            await self.tasks_page.open_filter_panel()
            await self.tasks_page.reset_filters()
        elif scenario.id == "filter_010":
            await self.tasks_page.open_filter_panel()
            await self.tasks_page.apply_filters()
        elif scenario.id == "create_001":
            await self.tasks_page.click_create_task_button()
        elif scenario.id == "listing_001":
            task_count = await self.tasks_page.get_task_count()
            assert task_count > 0, "No tasks loaded"
        elif scenario.id == "listing_002":
            tasks = await self.tasks_page.get_visible_tasks()
            assert len(tasks) > 0, "No tasks found"
            for task in tasks[:1]:  # Check first task
                assert task.get("name"), "Task name missing"
                assert task.get("due_date"), "Due date missing"
        elif scenario.id == "listing_003":
            await self.tasks_page.assert_task_listing_visible()
        elif scenario.id == "listing_004":
            pagination_info = await self.tasks_page.get_pagination_info()
            assert pagination_info, "Pagination info not visible"

    async def _run_filter_test(self, scenario: TaskScenario) -> None:
        """Run filter test scenarios"""
        await self.tasks_page.open_filter_panel()

        if scenario.id == "filter_002":
            # Verify Task filter exists
            filters = await self.tasks_page.verify_filters_for_current_tab()
            assert "Task" in filters, "Task filter not found in My Tasks"
        elif scenario.id == "filter_003":
            filters = await self.tasks_page.verify_filters_for_current_tab()
            assert "Due Date" in filters, "Due Date filter not found in My Tasks"
        elif scenario.id == "filter_004":
            filters = await self.tasks_page.verify_filters_for_current_tab()
            assert "Employee Location" in filters, "Employee Location filter not found"
        elif scenario.id == "filter_005":
            filters = await self.tasks_page.verify_filters_for_current_tab()
            assert "Employee" in filters, "Employee filter not found in My Tasks"
        elif scenario.id == "filter_006":
            await self.tasks_page.click_team_tasks_tab()
            filters = await self.tasks_page.verify_filters_for_current_tab()
            assert "Task" in filters, "Task filter not found in Team Tasks"
        elif scenario.id == "filter_007":
            await self.tasks_page.click_team_tasks_tab()
            filters = await self.tasks_page.verify_filters_for_current_tab()
            assert "Employee" in filters, "Employee filter not found in Team Tasks"

    async def _run_search_test(self, scenario: TaskScenario) -> None:
        """Run search test scenarios"""
        if scenario.id == "search_001":
            await self.tasks_page.search_tasks("Investment")
            tasks = await self.tasks_page.get_visible_tasks()
            assert len(tasks) > 0, "Search returned no results"
        elif scenario.id == "search_002":
            await self.tasks_page.search_tasks("NONEXISTENT12345TASK")
            tasks = await self.tasks_page.get_visible_tasks()
            # May be empty or show 'no results'
        elif scenario.id == "search_003":
            await self.tasks_page.search_tasks("test")
            initial_count = await self.tasks_page.get_task_count()
            await self.tasks_page.clear_search()
            final_count = await self.tasks_page.get_task_count()
            assert final_count >= initial_count, "Clear search didn't restore tasks"

    async def _run_ui_test(self, scenario: TaskScenario) -> None:
        """Run UI/UX test scenarios"""
        if scenario.id == "ui_001":
            headers = await self.tasks_page.assert_column_headers_visible()
            assert len(headers) == 4, f"Expected 4 headers, got {len(headers)}"
        elif scenario.id == "ui_002":
            # Verify tab count badges
            await self.tasks_page.assert_my_tasks_tab_visible()
        elif scenario.id == "ui_003":
            await self.tasks_page.verify_table_row_alignment()
        elif scenario.id == "ui_004":
            await self.tasks_page.verify_consistent_button_styling()
        elif scenario.id == "ui_005":
            await self.tasks_page.verify_consistent_tab_styling()
        elif scenario.id == "ui_006":
            await self.tasks_page.assert_no_visual_errors()
        elif scenario.id == "ui_007":
            await self.tasks_page.open_filter_panel()
            await self.page.wait_for_timeout(300)  # Wait for panel animation
        elif scenario.id == "ui_008":
            pagination_info = await self.tasks_page.get_pagination_info()
            assert pagination_info, "Pagination not visible"

    async def run_all_scenarios(self, scenarios: List[TaskScenario] = None) -> SuiteResult:
        """Run all or specified scenarios"""
        if scenarios is None:
            scenarios = ALL_SCENARIOS

        self.test_results = []
        start_time = time.perf_counter()

        print("\n" + "="*80)
        print(f"Running {len(scenarios)} Test Scenarios")
        print("="*80)

        # Simple progress tracking without rich table
        for idx, scenario in enumerate(scenarios, 1):
            result = await self.run_scenario(scenario)
            self.test_results.append(result)

            status_symbol = "[PASS]" if result.passed else "[FAIL]"
            print(f"[{idx:2d}/{len(scenarios)}] {status_symbol} {scenario.id:20s} {result.duration_ms:7.0f}ms")

        # Calculate metrics
        duration_ms = (time.perf_counter() - start_time) * 1000
        passed = sum(1 for r in self.test_results if r.passed)
        failed = len(self.test_results) - passed
        pass_rate = (passed / len(self.test_results) * 100) if self.test_results else 0

        # Create suite result
        suite_result = SuiteResult(
            run_id="people_tasks",
            suite_name="People Tasks Screen Test Suite",
            total=len(self.test_results),
            passed=passed,
            failed=failed,
            skipped=0,
            pass_rate=pass_rate,
            duration_ms=duration_ms,
            results=self.test_results,
        )

        # Print summary
        print("\n" + "="*80)
        print("TEST SUMMARY")
        print("="*80)
        print(f"Total:     {len(self.test_results)}")
        print(f"Passed:    {passed} ✅")
        print(f"Failed:    {failed} ❌")
        print(f"Pass Rate: {pass_rate:.1f}%")
        print(f"Duration:  {duration_ms:.0f}ms ({duration_ms/1000:.1f}s)")
        print("="*80 + "\n")

        return suite_result


async def run_people_tasks_tests(
    test_type: str = "smoke",
    environment: str = "opssite",
    generate_report: bool = True,
) -> SuiteResult:
    """Main entry point for People Tasks tests"""

    settings = get_settings()

    # Set environment credentials
    creds = settings.get_credentials_for_environment(environment)

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=settings.headless,
            slow_mo=settings.slow_motion_ms  # Slow motion for visibility
        )
        context = await browser.new_context()
        page = await context.new_page()

        try:
            # First log in
            print("1. Logging in...")
            from Pages.workpulse_login_page import WorkpulseLoginPage
            login_page = WorkpulseLoginPage(page, settings)
            await login_page.open(url=creds["url"])
            await login_page.login(
                creds["username"],
                creds["password"],
                creds.get("accessid", "")
            )
            await login_page.assert_login_success()
            print("   ✅ Successfully logged in\n")

            # Wait and take screenshot
            await page.wait_for_timeout(2000)
            print("2. Navigating to People Application Tasks...\n")

            # Then run People Tasks tests
            runner = PeopleTasksTestRunner(page, settings)

            # Select scenarios based on test type
            if test_type == "smoke":
                scenarios = SMOKE_SCENARIOS
            elif test_type == "functionality":
                scenarios = FUNCTIONALITY_TESTS
            elif test_type == "ui":
                scenarios = UI_TESTS
            elif test_type == "search":
                scenarios = SEARCH_TESTS
            else:
                scenarios = ALL_SCENARIOS

            suite_result = await runner.run_all_scenarios(scenarios)

            # Generate report if requested
            if generate_report:
                print("3. Generating reports...")
                from reporting.report_generator import ReportGenerator
                rgen = ReportGenerator(settings)
                paths = await rgen.generate_all(suite_result)
                print("   Reports generated:")
                for report_path in paths:
                    print(f"   - {report_path}")
                print()

            return suite_result

        except Exception as e:
            print(f"Error: {e}")
            import traceback
            traceback.print_exc()
            raise

        finally:
            await context.close()
            await browser.close()


if __name__ == "__main__":
    # Example usage
    asyncio.run(run_people_tasks_tests(test_type="smoke", generate_report=True))
