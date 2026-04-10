"""Core test execution engine — runs test suites and collects results."""

import asyncio
import logging
import time
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional

from playwright.async_api import Page

from config.settings import Settings
from core.browser_manager import BrowserManager
from core.base_page import BasePage
from core.screenshot_manager import ScreenshotManager
from core.exceptions import TestExecutionError, NavigationError, AssertionFailedError
from ai.self_healer import SelfHealer
from ai.bug_analyzer import AIBugAnalyzer, BugReport
from utils.helpers import generate_id, format_duration, calculate_pass_rate
from utils.retry_handler import RetryHandler

logger = logging.getLogger(__name__)


@dataclass
class StepResult:
    """Result of a single test step."""
    step_number: int
    action: str
    locator: str
    description: str
    passed: bool
    duration_ms: float
    error: str = ""
    healed_locator: str = ""
    screenshot: str = ""


@dataclass
class TestResult:
    """Result of a single test case execution."""
    id: str
    test_name: str
    suite_name: str
    passed: bool
    duration_ms: float
    page_url: str
    steps: List[StepResult] = field(default_factory=list)
    assertions: List[Dict[str, Any]] = field(default_factory=list)
    error: str = ""
    screenshot_path: str = ""
    bug_report: Optional[BugReport] = None
    healed_locators: int = 0
    started_at: str = field(default_factory=lambda: datetime.now().isoformat())

    @property
    def status(self) -> str:
        return "PASS" if self.passed else "FAIL"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "test_name": self.test_name,
            "suite_name": self.suite_name,
            "passed": self.passed,
            "status": self.status,
            "duration_ms": round(self.duration_ms, 2),
            "page_url": self.page_url,
            "error": self.error,
            "screenshot_path": self.screenshot_path,
            "healed_locators": self.healed_locators,
            "started_at": self.started_at,
            "steps": [vars(s) for s in self.steps],
        }


@dataclass
class SuiteResult:
    """Aggregated results for an entire test suite run."""
    run_id: str
    suite_name: str
    total: int
    passed: int
    failed: int
    skipped: int
    pass_rate: float
    duration_ms: float
    results: List[TestResult] = field(default_factory=list)
    bug_reports: List[BugReport] = field(default_factory=list)
    started_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "run_id": self.run_id,
            "suite_name": self.suite_name,
            "total": self.total,
            "passed": self.passed,
            "failed": self.failed,
            "skipped": self.skipped,
            "pass_rate": self.pass_rate,
            "duration_ms": round(self.duration_ms, 2),
            "started_at": self.started_at,
            "results": [r.to_dict() for r in self.results],
        }


class TestRunner:
    """Executes test suites with full support for:

    - Self-healing locators via ``SelfHealer``
    - AI bug analysis via ``AIBugAnalyzer``
    - Automatic screenshot on failure
    - Retry on transient failures
    - Parallel execution via asyncio semaphore

    Args:
        settings: Framework settings.
        healer: Optional self-healer instance.
        bug_analyzer: Optional AI bug analyzer.
    """

    def __init__(
        self,
        settings: Settings,
        healer: Optional[SelfHealer] = None,
        bug_analyzer: Optional[AIBugAnalyzer] = None,
    ) -> None:
        self.settings = settings
        self.healer = healer
        self.bug_analyzer = bug_analyzer
        self.screenshot_mgr = ScreenshotManager(settings)
        self.retry = RetryHandler(
            max_attempts=settings.max_retries,
            base_delay=1.0,
            exceptions=(TestExecutionError, AssertionFailedError),
        )

    async def run_suite(
        self,
        suite: Any,
        parallel: bool = False,
        max_concurrent: int = 3,
    ) -> SuiteResult:
        """Execute all tests in a suite.

        Args:
            suite: ``TestSuite`` object with tests list.
            parallel: Run tests concurrently.
            max_concurrent: Max parallel tests.

        Returns:
            ``SuiteResult`` with all test outcomes.
        """
        run_id = generate_id("run")
        logger.info(f"Starting suite: {suite.name!r} (run={run_id}) — {len(suite.tests)} tests")
        start = time.perf_counter()

        if parallel:
            results = await self._run_parallel(suite.tests, suite.name, max_concurrent)
        else:
            results = await self._run_sequential(suite.tests, suite.name)

        duration_ms = (time.perf_counter() - start) * 1000
        passed = sum(1 for r in results if r.passed)
        failed = len(results) - passed
        bug_reports = [r.bug_report for r in results if r.bug_report]

        suite_result = SuiteResult(
            run_id=run_id,
            suite_name=suite.name,
            total=len(results),
            passed=passed,
            failed=failed,
            skipped=0,
            pass_rate=calculate_pass_rate(passed, len(results)),
            duration_ms=duration_ms,
            results=results,
            bug_reports=bug_reports,
        )

        self._print_summary(suite_result)
        return suite_result

    async def run_single(
        self,
        test: Any,
        suite_name: str = "Standalone",
        page: Optional[Page] = None,
    ) -> TestResult:
        """Execute a single test case.

        Args:
            test: ``GeneratedTest`` or similar with steps/assertions.
            suite_name: Parent suite name for the result.
            page: Optional existing page to reuse.

        Returns:
            ``TestResult`` for this test.
        """
        result = TestResult(
            id=generate_id("result"),
            test_name=test.name,
            suite_name=suite_name,
            passed=False,
            duration_ms=0,
            page_url=getattr(test, "url", ""),
        )
        start = time.perf_counter()

        browser_manager = BrowserManager(self.settings)
        managed_page = page is None

        try:
            if managed_page:
                await browser_manager.launch()
                ctx = await browser_manager.new_context()
                page = await ctx.new_page()

            base = BasePage(page, self.settings)
            await self._execute_steps(test, base, page, result)

            result.passed = True
            result.page_url = page.url

        except (TestExecutionError, NavigationError, AssertionFailedError) as exc:
            result.passed = False
            result.error = str(exc)
            result.page_url = page.url if page else ""
            result.screenshot_path = await self.screenshot_mgr.capture_on_failure(
                page, test.name
            ) if page else ""

            if self.bug_analyzer and result.screenshot_path:
                try:
                    result.bug_report = await self.bug_analyzer.analyze_with_screenshot(
                        test_name=test.name,
                        failed_step=getattr(exc, "step", "unknown"),
                        error_message=str(exc),
                        page_url=result.page_url,
                        screenshot_path=result.screenshot_path,
                    )
                except Exception as ba_exc:
                    logger.warning(f"Bug analysis failed: {ba_exc}")

        except Exception as exc:
            result.passed = False
            result.error = f"Unexpected error: {exc}"
            logger.exception(f"Unexpected error in test {test.name!r}")
        finally:
            result.duration_ms = (time.perf_counter() - start) * 1000
            if managed_page:
                await browser_manager.close()

        status = "PASS" if result.passed else "FAIL"
        logger.info(
            f"  [{status}] {test.name} — {format_duration(result.duration_ms)}"
            + (f" ERROR: {result.error[:80]}" if result.error else "")
        )
        return result

    async def _execute_steps(
        self, test: Any, base: BasePage, page: Page, result: TestResult
    ) -> None:
        """Execute all steps and assertions of a single test."""
        for i, step in enumerate(getattr(test, "steps", [])):
            step_start = time.perf_counter()
            action = step.get("action", "")
            locator = step.get("locator", "")
            value = step.get("value", "")
            desc = step.get("description", f"Step {i+1}")

            step_result = StepResult(
                step_number=i + 1,
                action=action,
                locator=locator,
                description=desc,
                passed=False,
                duration_ms=0,
            )
            try:
                await self._dispatch_action(action, locator, value, base)
                step_result.passed = True
            except Exception as exc:
                # Attempt self-healing for locator errors
                if locator and self.healer:
                    try:
                        healed = await self.healer.heal(
                            page, locator, element_description=desc
                        )
                        if healed:
                            await self._dispatch_action_with_locator(
                                action, str(healed), value, base
                            )
                            step_result.passed = True
                            step_result.healed_locator = str(healed)
                            result.healed_locators += 1
                            logger.info(f"Self-healed step {i+1}")
                    except Exception:
                        pass

                if not step_result.passed:
                    step_result.error = str(exc)
                    step_result.duration_ms = (time.perf_counter() - step_start) * 1000
                    result.steps.append(step_result)
                    raise TestExecutionError(str(exc), step=desc)

            step_result.duration_ms = (time.perf_counter() - step_start) * 1000
            result.steps.append(step_result)

        # Run assertions
        for assertion in getattr(test, "assertions", []):
            await self._run_assertion(assertion, base, result)

    async def _dispatch_action(
        self, action: str, locator: str, value: str, base: BasePage
    ) -> None:
        if action == "navigate":
            await base.navigate(locator or value)
        elif action == "click":
            await base.click(locator)
        elif action in ("type", "fill"):
            await base.fill(locator, value)
        elif action == "select":
            await base.select_option(locator, value)
        elif action == "hover":
            await base.hover(locator)
        elif action == "press_key":
            await base.press_key(value)
        elif action == "scroll":
            await base.scroll_to(locator)
        elif action == "wait":
            await base.waits.for_network_idle()
        elif action == "assert_visible":
            await base.assert_visible(locator)
        elif action == "assert_text":
            await base.assert_text(locator, value)
        elif action == "assert_url":
            await base.assert_url_contains(value)
        elif action == "assert_title":
            await base.assert_title(value)
        else:
            logger.warning(f"Unknown action: {action!r} — skipping")

    async def _dispatch_action_with_locator(
        self, action: str, healed_locator: str, value: str, base: BasePage
    ) -> None:
        await self._dispatch_action(action, healed_locator, value, base)

    async def _run_assertion(
        self, assertion: Dict, base: BasePage, result: TestResult
    ) -> None:
        a_type = assertion.get("type", "")
        a_locator = assertion.get("locator", "")
        a_expected = str(assertion.get("expected", ""))
        desc = assertion.get("description", a_type)

        try:
            if a_type == "visible":
                await base.assert_visible(a_locator)
            elif a_type == "text":
                await base.assert_text(a_locator, a_expected)
            elif a_type == "url":
                await base.assert_url_contains(a_expected)
            elif a_type == "title":
                await base.assert_title(a_expected)
            elif a_type == "count":
                await base.assert_count(a_locator, int(a_expected))
            elif a_type == "enabled":
                await base.assert_enabled(a_locator)
            result.assertions.append({"description": desc, "passed": True})
        except Exception as exc:
            result.assertions.append({"description": desc, "passed": False, "error": str(exc)})
            raise AssertionFailedError(f"Assertion failed: {desc} — {exc}")

    async def _run_sequential(
        self, tests: list, suite_name: str
    ) -> List[TestResult]:
        results = []
        for test in tests:
            result = await self.run_single(test, suite_name)
            results.append(result)
        return results

    async def _run_parallel(
        self, tests: list, suite_name: str, max_concurrent: int
    ) -> List[TestResult]:
        semaphore = asyncio.Semaphore(max_concurrent)

        async def run_with_semaphore(test):
            async with semaphore:
                return await self.run_single(test, suite_name)

        return await asyncio.gather(*[run_with_semaphore(t) for t in tests])

    @staticmethod
    def _print_summary(result: SuiteResult) -> None:
        logger.info("─" * 60)
        logger.info(f"Suite: {result.suite_name}")
        logger.info(
            f"Total: {result.total}  Passed: {result.passed}  "
            f"Failed: {result.failed}  "
            f"Pass rate: {result.pass_rate:.1f}%  "
            f"Duration: {format_duration(result.duration_ms)}"
        )
        logger.info("─" * 60)
