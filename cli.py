"""AI Web Testing Framework — Command Line Interface."""

import asyncio
import json
import logging
import sys
from pathlib import Path
from typing import Optional

import click
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import print as rprint

from config.settings import get_settings
from core.browser_manager import BrowserManager
from core.test_runner import TestRunner
from ai.llm_manager import LLMManager
from ai.test_generator import AITestGenerator
from ai.self_healer import SelfHealer
from ai.bug_analyzer import AIBugAnalyzer
from ai.visual_analyzer import AIVisualAnalyzer
from reporting.report_generator import ReportGenerator
from reporting.bug_reporter import BugReporter
from utils.dom_analyzer import DOMAnalyzer
from utils.helpers import format_duration

console = Console()


def setup_logging(level: str) -> None:
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )
    logging.getLogger("playwright").setLevel(logging.WARNING)
    logging.getLogger("httpx").setLevel(logging.WARNING)


@click.group()
@click.option("--log-level", default="INFO", help="Logging level (DEBUG/INFO/WARNING/ERROR)")
@click.pass_context
def cli(ctx: click.Context, log_level: str) -> None:
    """AI-Powered Web Testing Framework — test any website with AI assistance."""
    ctx.ensure_object(dict)
    settings = get_settings()
    setup_logging(log_level or settings.log_level)
    ctx.obj["settings"] = settings


# ── generate-ai ───────────────────────────────────────────────────────────────

@cli.command("generate-ai")
@click.option("--url", required=True, help="Target URL to generate tests for")
@click.option("--description", "-d", default="Test all UI functionality",
              help="What to test (natural language)")
@click.option("--types", "-t", multiple=True,
              default=["smoke", "functional", "negative"],
              help="Test types: smoke functional negative accessibility edge_case")
@click.option("--count", "-n", default=10, help="Number of test cases to generate")
@click.option("--output", "-o", help="Output Python file path")
@click.option("--provider", default=None, help="AI provider: openai|anthropic|google")
@click.option("--use-screenshot", is_flag=True, help="Use vision AI with page screenshot")
@click.pass_context
def generate_ai(
    ctx, url: str, description: str, types: tuple, count: int,
    output: Optional[str], provider: Optional[str], use_screenshot: bool
) -> None:
    """Generate test cases for any URL using AI.

    Examples:\n
      python cli.py generate-ai --url https://example.com -d "test login and signup"\n
      python cli.py generate-ai --url https://shop.com -t functional -t negative -n 15
    """
    settings = ctx.obj["settings"]
    if provider:
        settings.default_ai_provider = provider

    async def _run():
        console.print(Panel(
            f"[bold blue]AI Test Generator[/bold blue]\n"
            f"URL: [cyan]{url}[/cyan]\n"
            f"Types: [yellow]{', '.join(types)}[/yellow]\n"
            f"Count: [yellow]{count}[/yellow]",
            title="Generating Tests"
        ))

        llm = LLMManager(settings)
        generator = AITestGenerator(settings, llm)
        dom_context = ""

        if use_screenshot:
            browser = BrowserManager(settings)
            async with browser:
                ctx_b = await browser.new_context()
                page = await ctx_b.new_page()
                await page.goto(url, wait_until="networkidle")
                dom_context = await DOMAnalyzer(page).extract_as_text()
                from core.screenshot_manager import ScreenshotManager
                ss_mgr = ScreenshotManager(settings)
                ss_path = await ss_mgr.capture(page, "ai_context")
                suite = await generator.generate_from_screenshot(url, ss_path, description, count)
        else:
            # Still get DOM context for better generation
            try:
                browser = BrowserManager(settings)
                async with browser:
                    ctx_b = await browser.new_context()
                    page = await ctx_b.new_page()
                    await page.goto(url, wait_until="domcontentloaded")
                    dom_context = await DOMAnalyzer(page).extract_as_text()
            except Exception as exc:
                console.print(f"[yellow]⚠ Could not capture DOM context: {exc}[/yellow]")
            suite = await generator.generate_from_url(
                url, description, list(types), count, dom_context
            )

        py_path = await generator.generate_pytest_file(suite, output)
        json_path = py_path.replace(".py", "_config.json")
        with open(json_path, "w") as f:
            json.dump(suite.to_dict(), f, indent=2)

        table = Table(title=f"Generated {len(suite.tests)} Test Cases")
        table.add_column("#", style="dim")
        table.add_column("Test Name", style="cyan")
        table.add_column("Priority", style="yellow")
        table.add_column("Steps")
        table.add_column("Assertions")
        for i, t in enumerate(suite.tests, 1):
            table.add_row(
                str(i), t.name, t.priority,
                str(len(t.steps)), str(len(t.assertions))
            )
        console.print(table)
        console.print(f"\n[green]✓ Pytest file:[/green] {py_path}")
        console.print(f"[green]✓ Config JSON:[/green] {json_path}")
        console.print(f"\n[dim]Run with: pytest {py_path} -v[/dim]")

    asyncio.run(_run())


# ── run ───────────────────────────────────────────────────────────────────────

@cli.command("run")
@click.option("--file", "-f", "test_file", help="Path to test config JSON file")
@click.option("--url", help="Run a quick health check against a URL")
@click.option("--parallel", is_flag=True, help="Run tests in parallel")
@click.option("--concurrent", default=3, help="Max concurrent tests (parallel mode)")
@click.option("--browser", default=None, help="Browser: chromium|firefox|webkit")
@click.option("--headed", is_flag=True, help="Run with visible browser window")
@click.option("--report", is_flag=True, help="Generate reports after run")
@click.option("--no-heal", is_flag=True, help="Disable self-healing")
@click.option("--bug-analysis", is_flag=True, help="Enable AI bug analysis for failures")
@click.pass_context
def run_tests(
    ctx, test_file: Optional[str], url: Optional[str],
    parallel: bool, concurrent: int, browser: Optional[str],
    headed: bool, report: bool, no_heal: bool, bug_analysis: bool
) -> None:
    """Run web UI tests from a JSON config file.

    Examples:\n
      python cli.py run --file examples/test_configs/google_tests.json --report\n
      python cli.py run --url https://example.com --headed
    """
    settings = ctx.obj["settings"]
    if browser:
        settings.browser = browser
    if headed:
        settings.headless = False

    async def _run():
        llm = LLMManager(settings) if (not no_heal or bug_analysis) else None
        healer = SelfHealer(settings, llm) if (not no_heal and llm) else None
        analyzer = AIBugAnalyzer(settings, llm) if (bug_analysis and llm) else None
        runner = TestRunner(settings, healer, analyzer)

        if url:
            from ai.test_generator import TestSuite, GeneratedTest
            suite = TestSuite(
                id="quick", name="Quick Check", url=url, description="URL health check"
            )
            suite.tests.append(GeneratedTest(
                id="tc1", name=f"Load {url}", description="Page loads without errors",
                url=url,
                steps=[{"action": "navigate", "locator": url, "description": "Navigate to URL"}],
                assertions=[{"type": "visible", "locator": "body", "description": "Page body is visible"}],
            ))
        elif test_file:
            config_path = Path(test_file)
            if not config_path.exists():
                console.print(f"[red]File not found: {test_file}[/red]")
                sys.exit(1)
            config = json.loads(config_path.read_text())
            suite = _load_suite_from_config(config)
        else:
            console.print("[red]Provide --file or --url[/red]")
            sys.exit(1)

        console.print(Panel(
            f"[bold]Suite:[/bold] {suite.name}\n"
            f"[bold]Tests:[/bold] {len(suite.tests)}\n"
            f"[bold]Browser:[/bold] {settings.browser} "
            f"({'headed' if not settings.headless else 'headless'})\n"
            f"[bold]Mode:[/bold] {'parallel' if parallel else 'sequential'}\n"
            f"[bold]Self-healing:[/bold] {'disabled' if no_heal else 'enabled'}\n"
            f"[bold]AI Bug Analysis:[/bold] {'enabled' if bug_analysis else 'disabled'}",
            title="Test Run"
        ))

        result = await runner.run_suite(suite, parallel=parallel, max_concurrent=concurrent)
        _print_results(result)

        if report:
            rgen = ReportGenerator(settings)
            paths = await rgen.generate_all(result)
            console.print("\n[green]Reports generated:[/green]")
            for p in paths:
                console.print(f"  [cyan]{p}[/cyan]")

            if result.bug_reports:
                breporter = BugReporter(settings)
                bug_paths = await breporter.export_all(result.bug_reports, result.run_id, result.suite_name)
                console.print("\n[yellow]Bug reports:[/yellow]")
                for p in bug_paths:
                    console.print(f"  [cyan]{p}[/cyan]")

        sys.exit(0 if result.failed == 0 else 1)

    asyncio.run(_run())


# ── find-locators ─────────────────────────────────────────────────────────────

@cli.command("find-locators")
@click.option("--url", required=True, help="Page URL to analyze")
@click.option("--element", "-e", required=True, help="Element description (natural language)")
@click.option("--validate", is_flag=True, help="Validate locators against live page")
@click.pass_context
def find_locators(ctx, url: str, element: str, validate: bool) -> None:
    """Find stable locators for an element using AI.

    Example:\n
      python cli.py find-locators --url https://google.com --element "search input box"
    """
    settings = ctx.obj["settings"]

    async def _run():
        from ai.locator_finder import AILocatorFinder

        llm = LLMManager(settings)
        finder = AILocatorFinder(settings, llm)

        browser = BrowserManager(settings)
        async with browser:
            ctx_b = await browser.new_context()
            page = await ctx_b.new_page()
            await page.goto(url, wait_until="networkidle")
            dom = await DOMAnalyzer(page).extract_as_text()

            if validate:
                suggestion = await finder.find_and_validate(page, element, dom)
                if suggestion:
                    console.print(Panel(
                        f"[green]Validated Locator:[/green]\n"
                        f"  [cyan]{suggestion.locator}[/cyan]\n"
                        f"  Strategy: {suggestion.strategy}\n"
                        f"  Confidence: {suggestion.confidence:.0%}\n"
                        f"  Reason: {suggestion.reasoning}",
                        title="Best Locator Found"
                    ))
                else:
                    console.print("[red]No valid locator found[/red]")
            else:
                suggestions = await finder.find_locators(page, element, dom, max_suggestions=8)
                table = Table(title=f"Locator Suggestions for: {element!r}")
                table.add_column("Confidence", style="yellow")
                table.add_column("Strategy", style="cyan")
                table.add_column("Locator")
                table.add_column("Reasoning", style="dim")
                for s in suggestions:
                    table.add_row(
                        f"{s.confidence:.0%}", s.strategy,
                        s.locator, s.reasoning[:60]
                    )
                console.print(table)

    asyncio.run(_run())


# ── analyze-visual ────────────────────────────────────────────────────────────

@cli.command("analyze-visual")
@click.option("--url", required=True, help="URL to capture and analyze")
@click.option("--context", default="General UI quality check", help="What to evaluate")
@click.option("--baseline", help="Compare against this baseline screenshot")
@click.pass_context
def analyze_visual(ctx, url: str, context: str, baseline: Optional[str]) -> None:
    """Analyze a page screenshot for UI issues using AI vision.

    Example:\n
      python cli.py analyze-visual --url https://example.com
    """
    settings = ctx.obj["settings"]

    async def _run():
        from core.screenshot_manager import ScreenshotManager

        llm = LLMManager(settings)
        analyzer_v = AIVisualAnalyzer(settings, llm)
        ss_mgr = ScreenshotManager(settings)

        browser = BrowserManager(settings)
        async with browser:
            ctx_b = await browser.new_context()
            page = await ctx_b.new_page()
            await page.goto(url, wait_until="networkidle")
            ss_path = await ss_mgr.capture(page, "visual_analysis")
            console.print(f"[dim]Screenshot: {ss_path}[/dim]")

        if baseline:
            result = await analyzer_v.compare_screenshots(baseline, ss_path, url, context)
            rprint(result)
        else:
            result = await analyzer_v.analyze_screenshot(ss_path, url, context)
            console.print(Panel(
                f"[bold]Score:[/bold] {result.overall_score:.0%}\n"
                f"[bold]Passed:[/bold] {'[green]Yes[/green]' if result.passed else '[red]No[/red]'}\n"
                f"[bold]Issues:[/bold] {len(result.issues)}\n\n"
                f"{result.summary}",
                title="Visual Analysis"
            ))
            if result.issues:
                table = Table(title="Issues Found")
                table.add_column("Severity", style="yellow")
                table.add_column("Category", style="cyan")
                table.add_column("Description")
                table.add_column("Suggestion", style="dim")
                for issue in result.issues:
                    table.add_row(
                        issue.severity, issue.category,
                        issue.description[:60], issue.suggestion[:60]
                    )
                console.print(table)

    asyncio.run(_run())


# ── heal-check ────────────────────────────────────────────────────────────────

@cli.command("heal-check")
@click.pass_context
def heal_check(ctx) -> None:
    """Show self-healing history and statistics."""
    settings = ctx.obj["settings"]
    llm = LLMManager(settings)
    healer = SelfHealer(settings, llm)
    stats = healer.healing_stats

    console.print(Panel(
        f"[bold]Total healed locators:[/bold] {stats['total_healed']}",
        title="Self-Healing Stats"
    ))

    if stats["records"]:
        table = Table(title="Healing History")
        table.add_column("Original Locator", style="red")
        table.add_column("Healed Locator", style="green")
        table.add_column("Times Healed", style="cyan")
        for record in stats["records"]:
            table.add_row(record["original"][:50], record["healed"][:50], str(record["count"]))
        console.print(table)


# ── Helpers ───────────────────────────────────────────────────────────────────

def _load_suite_from_config(config: dict):
    """Load a TestSuite from a JSON config dict."""
    from ai.test_generator import TestSuite, GeneratedTest

    suite = TestSuite(
        id=config.get("id", "suite"),
        name=config.get("name", "Test Suite"),
        url=config.get("url", ""),
        description=config.get("description", ""),
    )
    for t in config.get("tests", []):
        suite.tests.append(GeneratedTest(
            id=t.get("id", "tc"),
            name=t.get("name", "Test"),
            description=t.get("description", ""),
            url=t.get("url", suite.url),
            steps=t.get("steps", []),
            assertions=t.get("assertions", []),
            tags=t.get("tags", []),
            priority=t.get("priority", "medium"),
        ))
    return suite


def _print_results(result) -> None:
    """Print test results as a rich table."""
    table = Table(title=f"Results: {result.suite_name}")
    table.add_column("#", style="dim", width=4)
    table.add_column("Test Name", style="cyan")
    table.add_column("Status", width=8)
    table.add_column("Duration", width=10)
    table.add_column("Healed", width=8)
    table.add_column("Error", style="red")

    for i, r in enumerate(result.results, 1):
        status_style = "green" if r.passed else "red"
        table.add_row(
            str(i),
            r.test_name,
            f"[{status_style}]{r.status}[/{status_style}]",
            format_duration(r.duration_ms),
            str(r.healed_locators) if r.healed_locators else "-",
            r.error[:60] if r.error else "",
        )

    console.print(table)
    rate_style = "green" if result.pass_rate >= 90 else "yellow" if result.pass_rate >= 70 else "red"
    console.print(
        f"\n[bold]Total:[/bold] {result.total}  "
        f"[green]Passed:[/green] {result.passed}  "
        f"[red]Failed:[/red] {result.failed}  "
        f"[{rate_style}]Pass Rate: {result.pass_rate:.1f}%[/{rate_style}]  "
        f"Duration: {format_duration(result.duration_ms)}"
    )


@cli.command("verify-login")
@click.option("--url", default=None, help="Override LOGIN_URL from .env")
@click.option("--username", default=None, help="Override LOGIN_USERNAME from .env")
@click.option("--password", default=None, help="Override LOGIN_PASSWORD from .env")
@click.option("--report", is_flag=True, help="Generate reports (HTML, JSON, PDF)")
@click.pass_context
def verify_login(ctx, url: Optional[str], username: Optional[str], password: Optional[str], report: bool) -> None:
    """Run one real positive login verification against the configured website."""
    settings = ctx.obj["settings"]

    if url:
        settings.login_url = url
    if username:
        settings.login_username = username
    if password:
        settings.login_password = password

    async def _run():
        from Pages.workpulse_login_page import WorkpulseLoginPage
        from core.exceptions import ConfigurationError
        from playwright.async_api import async_playwright
        import time

        if not settings.login_url:
            raise ConfigurationError("LOGIN_URL is missing.")
        if not settings.login_username:
            raise ConfigurationError("LOGIN_USERNAME is missing.")
        if not settings.login_password:
            raise ConfigurationError("LOGIN_PASSWORD is missing.")

        console.print(Panel(
            f"[bold blue]Login Verification[/bold blue]\n"
            f"URL: [cyan]{settings.login_url}[/cyan]\n"
            f"Browser: [yellow]{settings.browser}[/yellow]\n"
            f"Headless: [yellow]{settings.headless}[/yellow]",
            title="Verify Login"
        ))

        async with async_playwright() as p:
            browser_type = getattr(p, settings.browser, None)
            if browser_type is None:
                raise ConfigurationError(f"Unsupported browser: {settings.browser}")

            browser = await browser_type.launch(headless=settings.headless)
            context = await browser.new_context()
            page = await context.new_page()

            start_time = time.perf_counter()
            result = None
            try:
                login_page = WorkpulseLoginPage(page, settings)
                await login_page.open()
                await login_page.login(settings.login_username, settings.login_password, settings.login_accessid)
                await login_page.assert_login_success()
                duration_ms = (time.perf_counter() - start_time) * 1000
                console.print("[green]✓ Login verification passed[/green]")

                # Create a TestResult for reporting
                from core.test_runner import TestResult, SuiteResult, StepResult
                test_result = TestResult(
                    id="login_verification",
                    test_name="Workpulse Login Verification",
                    suite_name="Login Verification Suite",
                    passed=True,
                    duration_ms=duration_ms,
                    page_url=page.url,
                )
                test_result.steps.append(StepResult(
                    step_number=1,
                    action="navigate",
                    locator=settings.login_url,
                    description="Navigate to login page",
                    passed=True,
                    duration_ms=0,
                ))
                test_result.steps.append(StepResult(
                    step_number=2,
                    action="login",
                    locator="form",
                    description="Fill credentials and submit",
                    passed=True,
                    duration_ms=0,
                ))

                # Create SuiteResult for reporting
                result = SuiteResult(
                    run_id="login_verify",
                    suite_name="Login Verification Suite",
                    total=1,
                    passed=1,
                    failed=0,
                    skipped=0,
                    pass_rate=100.0,
                    duration_ms=duration_ms,
                    results=[test_result],
                )

            except Exception as exc:
                duration_ms = (time.perf_counter() - start_time) * 1000
                console.print(f"[red]Login verification failed:[/red] {exc}")

                # Create a failed TestResult for reporting
                from core.test_runner import TestResult, SuiteResult
                test_result = TestResult(
                    id="login_verification",
                    test_name="Workpulse Login Verification",
                    suite_name="Login Verification Suite",
                    passed=False,
                    duration_ms=duration_ms,
                    page_url=page.url,
                    error=str(exc),
                )

                result = SuiteResult(
                    run_id="login_verify",
                    suite_name="Login Verification Suite",
                    total=1,
                    passed=0,
                    failed=1,
                    skipped=0,
                    pass_rate=0.0,
                    duration_ms=duration_ms,
                    results=[test_result],
                )

                if report:
                    # Generate reports even on failure
                    from reporting.report_generator import ReportGenerator
                    rgen = ReportGenerator(settings)
                    paths = await rgen.generate_all(result)
                    console.print("\n[yellow]Reports generated (verification failed):[/yellow]")
                    for p in paths:
                        console.print(f"  [cyan]{p}[/cyan]")

                raise SystemExit(1)
            finally:
                await context.close()
                await browser.close()

            # Generate reports if requested
            if report and result:
                from reporting.report_generator import ReportGenerator
                rgen = ReportGenerator(settings)
                paths = await rgen.generate_all(result)
                console.print("\n[green]Reports generated:[/green]")
                for p in paths:
                    console.print(f"  [cyan]{p}[/cyan]")

    try:
        asyncio.run(_run())
    except SystemExit as e:
        raise e
    except Exception as exc:
        console.print(f"[red]Unexpected error:[/red] {exc}")
        raise SystemExit(1)


# ── verify-login-suite ────────────────────────────────────────────────────────

@cli.command("verify-login-suite")
@click.option("--report", is_flag=True, help="Generate reports (HTML, JSON, PDF)")
@click.option("--verbose", "-v", is_flag=True, help="Show detailed scenario output")
@click.pass_context
def verify_login_suite(ctx, report: bool, verbose: bool) -> None:
    """Run comprehensive login test suite with positive and negative scenarios."""
    settings = ctx.obj["settings"]

    async def _run():
        from Pages.workpulse_login_page import WorkpulseLoginPage
        from core.exceptions import ConfigurationError
        from core.test_runner import TestResult, SuiteResult, StepResult
        from playwright.async_api import async_playwright
        from tests.login_scenarios import ALL_SCENARIOS
        import time

        if not settings.login_url:
            raise ConfigurationError("LOGIN_URL is missing.")

        console.print(Panel(
            f"[bold blue]Login Test Suite[/bold blue]\n"
            f"URL: [cyan]{settings.login_url}[/cyan]\n"
            f"Browser: [yellow]{settings.browser}[/yellow]\n"
            f"Headless: [yellow]{settings.headless}[/yellow]\n"
            f"Scenarios: [yellow]{len(ALL_SCENARIOS)}[/yellow]",
            title="Comprehensive Login Testing"
        ))

        suite_start_time = time.perf_counter()
        test_results = []

        progress_table = Table(title="Scenario Execution Progress")
        progress_table.add_column("#", style="dim", width=4)
        progress_table.add_column("ID", style="cyan", width=15)
        progress_table.add_column("Name", style="white")
        progress_table.add_column("Expected", width=10)
        progress_table.add_column("Result", width=10)
        progress_table.add_column("Status", width=10)
        progress_table.add_column("Duration", width=10)

        async with async_playwright() as p:
            browser_type = getattr(p, settings.browser, None)
            if browser_type is None:
                raise ConfigurationError(f"Unsupported browser: {settings.browser}")

            for idx, scenario in enumerate(ALL_SCENARIOS, 1):
                browser = await browser_type.launch(headless=settings.headless)
                context = await browser.new_context()
                page = await context.new_page()

                scenario_start_time = time.perf_counter()
                test_result = None

                try:
                    login_page = WorkpulseLoginPage(page, settings)
                    await login_page.open()

                    expected_outcome = "PASS" if scenario.should_pass else "FAIL"
                    actual_outcome = None
                    error_msg = None

                    try:
                        await login_page.login(
                            scenario.username,
                            scenario.password,
                            scenario.access_id if scenario.access_id else ""
                        )
                        await login_page.assert_login_success()
                        actual_outcome = "PASS"
                        test_passed = scenario.should_pass
                    except Exception as login_exc:
                        actual_outcome = "FAIL"
                        error_msg = str(login_exc)
                        test_passed = not scenario.should_pass

                    duration_ms = (time.perf_counter() - scenario_start_time) * 1000

                    test_result = TestResult(
                        id=scenario.id,
                        test_name=scenario.name,
                        suite_name="Login Test Suite",
                        passed=test_passed,
                        duration_ms=duration_ms,
                        page_url=page.url,
                        error=error_msg,
                    )
                    test_result.steps.append(StepResult(
                        step_number=1,
                        action="navigate",
                        locator=settings.login_url,
                        description=f"Navigate to login page",
                        passed=True,
                        duration_ms=0,
                    ))
                    test_result.steps.append(StepResult(
                        step_number=2,
                        action="login",
                        locator="form",
                        description=f"{scenario.description}",
                        passed=test_passed,
                        duration_ms=duration_ms,
                    ))

                    test_results.append(test_result)

                    status_color = "green" if test_passed else "red"
                    progress_table.add_row(
                        str(idx),
                        scenario.id,
                        scenario.name[:30],
                        expected_outcome,
                        actual_outcome,
                        f"[{status_color}]{'✓ PASS' if test_passed else '✗ FAIL'}[/{status_color}]",
                        f"{duration_ms:.0f}ms"
                    )

                    if verbose:
                        outcome_symbol = "✓" if test_passed else "✗"
                        console.print(
                            f"{outcome_symbol} [{idx:2d}] {scenario.id:15s} "
                            f"Expected: {expected_outcome:4s} → Actual: {actual_outcome:4s} "
                            f"({duration_ms:.0f}ms)"
                        )

                except Exception as exc:
                    duration_ms = (time.perf_counter() - scenario_start_time) * 1000
                    console.print(
                        f"[red]✗ Scenario {scenario.id} encountered unexpected error:[/red] {exc}"
                    )
                    test_result = TestResult(
                        id=scenario.id,
                        test_name=scenario.name,
                        suite_name="Login Test Suite",
                        passed=False,
                        duration_ms=duration_ms,
                        page_url=page.url,
                        error=str(exc),
                    )
                    test_results.append(test_result)

                finally:
                    await context.close()
                    await browser.close()

        suite_duration_ms = (time.perf_counter() - suite_start_time) * 1000
        total_tests = len(test_results)
        passed_tests = sum(1 for r in test_results if r.passed)
        failed_tests = total_tests - passed_tests
        pass_rate = (passed_tests / total_tests * 100) if total_tests > 0 else 0

        console.print(progress_table)

        suite_result = SuiteResult(
            run_id="login_suite",
            suite_name="Comprehensive Login Test Suite",
            total=total_tests,
            passed=passed_tests,
            failed=failed_tests,
            skipped=0,
            pass_rate=pass_rate,
            duration_ms=suite_duration_ms,
            results=test_results,
        )

        rate_style = "green" if pass_rate >= 90 else "yellow" if pass_rate >= 70 else "red"
        console.print(Panel(
            f"[bold]Test Summary[/bold]\n"
            f"Total: [cyan]{total_tests}[/cyan]\n"
            f"Passed: [green]{passed_tests}[/green]\n"
            f"Failed: [red]{failed_tests}[/red]\n"
            f"Pass Rate: [{rate_style}]{pass_rate:.1f}%[/{rate_style}]\n"
            f"Duration: [yellow]{suite_duration_ms:.0f}ms[/yellow]",
            title="Suite Results"
        ))

        if report:
            from reporting.report_generator import ReportGenerator
            rgen = ReportGenerator(settings)
            paths = await rgen.generate_all(suite_result)
            console.print("\n[green]Reports generated:[/green]")
            for p in paths:
                console.print(f"  [cyan]{p}[/cyan]")

    try:
        asyncio.run(_run())
    except Exception as exc:
        console.print(f"[red]Error:[/red] {exc}")
        raise SystemExit(1)


# ── verify-login-multi-env ────────────────────────────────────────────────────

@cli.command("verify-login-multi-env")
@click.option("--environment", "-e", required=True, 
              type=click.Choice(["opssite", "devsite", "staging", "production"]),
              help="Test environment: opssite, devsite, staging, or production")
@click.option("--test-types", "-t", default=None,
              help="Test types to run (comma-separated): smoke, integration, sanity")
@click.option("--report", is_flag=True, help="Generate reports (HTML, JSON, PDF)")
@click.option("--verbose", "-v", is_flag=True, help="Show detailed scenario output")
@click.pass_context
def verify_login_multi_env(ctx, environment: str, test_types: Optional[str], report: bool, verbose: bool) -> None:
    """Run login tests for specific environment with selected test types.

    Examples:
        python cli.py verify-login-multi-env --environment opssite --test-types smoke,integration --report
        python cli.py verify-login-multi-env -e devsite -t integration --report --verbose
        python cli.py verify-login-multi-env -e staging -t smoke,sanity --report
        python cli.py verify-login-multi-env -e production -t sanity --report
    """
    settings = ctx.obj["settings"]

    async def _run():
        from Pages.workpulse_login_page import WorkpulseLoginPage
        from core.exceptions import ConfigurationError
        from core.test_runner import TestResult, SuiteResult, StepResult
        from playwright.async_api import async_playwright
        from tests.login_scenarios_multi_env import get_scenarios_for_environment_and_types
        import time

        # Get credentials for environment
        try:
            creds = settings.get_credentials_for_environment(environment)
        except ValueError as e:
            raise ConfigurationError(str(e))

        if not creds["url"]:
            raise ConfigurationError(f"URL not configured for {environment}")
        if not creds["username"]:
            raise ConfigurationError(f"Username not configured for {environment}")
        if not creds["password"]:
            raise ConfigurationError(f"Password not configured for {environment}")

        # Determine test types to run
        if test_types:
            types_to_run = [t.strip().lower() for t in test_types.split(",")]
        else:
            # Use recommended test types for environment
            types_to_run = settings.get_test_types_for_environment(environment)

        # Validate test types
        valid_types = ["smoke", "integration", "sanity"]
        for tt in types_to_run:
            if tt not in valid_types:
                raise ConfigurationError(f"Invalid test type: {tt}. Must be one of: {', '.join(valid_types)}")

        console.print(Panel(
            f"[bold blue]Multi-Environment Login Testing[/bold blue]\n"
            f"Environment: [cyan]{environment.upper()}[/cyan]\n"
            f"URL: [cyan]{creds['url']}[/cyan]\n"
            f"Test Types: [yellow]{', '.join(types_to_run).upper()}[/yellow]\n"
            f"Browser: [yellow]{settings.browser}[/yellow]\n"
            f"Headless: [yellow]{settings.headless}[/yellow]",
            title="Test Configuration"
        ))

        # Load scenarios for this environment and test types
        all_scenarios = get_scenarios_for_environment_and_types(environment, types_to_run)

        if not all_scenarios:
            console.print(f"[yellow]No scenarios found for environment '{environment}' with test types: {', '.join(types_to_run)}[/yellow]")
            return

        console.print(Panel(
            f"[bold]{len(all_scenarios)} scenarios[/bold] will be executed",
            title="Scenario Count"
        ))

        suite_start_time = time.perf_counter()
        test_results = []

        # Progress table
        progress_table = Table(title="Scenario Execution Progress")
        progress_table.add_column("#", style="dim", width=4)
        progress_table.add_column("ID", style="cyan", width=20)
        progress_table.add_column("Name", style="white")
        progress_table.add_column("Type", width=12)
        progress_table.add_column("Result", width=10)
        progress_table.add_column("Status", width=10)
        progress_table.add_column("Duration", width=10)

        async with async_playwright() as p:
            browser_type = getattr(p, settings.browser, None)
            if browser_type is None:
                raise ConfigurationError(f"Unsupported browser: {settings.browser}")

            for idx, scenario in enumerate(all_scenarios, 1):
                browser = await browser_type.launch(headless=settings.headless)
                context = await browser.new_context()
                page = await context.new_page()

                scenario_start_time = time.perf_counter()
                test_result = None

                try:
                    login_page = WorkpulseLoginPage(page, settings)
                    await login_page.open(url=creds['url'])  # Pass environment-specific URL

                    # Replace placeholder credentials with actual environment credentials
                    username = scenario.username
                    password = scenario.password
                    access_id = scenario.access_id

                    # Use environment credentials for valid scenarios
                    if scenario.should_pass:
                        username = creds["username"]
                        password = creds["password"]
                        access_id = creds.get("accessid", "")

                    # Determine expected outcome
                    expected_outcome = "PASS" if scenario.should_pass else "FAIL"
                    actual_outcome = None
                    error_msg = None

                    try:
                        # Attempt login with scenario credentials
                        await login_page.login(
                            username,
                            password,
                            access_id if access_id else ""
                        )
                        await login_page.assert_login_success()
                        actual_outcome = "PASS"
                        test_passed = scenario.should_pass
                    except Exception as login_exc:
                        actual_outcome = "FAIL"
                        error_msg = str(login_exc)
                        test_passed = not scenario.should_pass

                    duration_ms = (time.perf_counter() - scenario_start_time) * 1000

                    # Create TestResult
                    test_result = TestResult(
                        id=scenario.id,
                        test_name=scenario.name,
                        suite_name=f"{environment.upper()} - {', '.join(types_to_run).upper()} Tests",
                        passed=test_passed,
                        duration_ms=duration_ms,
                        page_url=page.url,
                        error=error_msg,
                    )
                    test_result.steps.append(StepResult(
                        step_number=1,
                        action="navigate",
                        locator=creds['url'],
                        description=f"Navigate to {environment} login page",
                        passed=True,
                        duration_ms=0,
                    ))
                    test_result.steps.append(StepResult(
                        step_number=2,
                        action="login",
                        locator="form",
                        description=scenario.description,
                        passed=test_passed,
                        duration_ms=duration_ms,
                    ))

                    test_results.append(test_result)

                    # Add row to progress table
                    test_type_str = ", ".join(scenario.test_types)[:10]
                    status_color = "green" if test_passed else "red"
                    progress_table.add_row(
                        str(idx),
                        scenario.id,
                        scenario.name[:30],
                        test_type_str,
                        expected_outcome,
                        f"[{status_color}]{'✓ PASS' if test_passed else '✗ FAIL'}[/{status_color}]",
                        f"{duration_ms:.0f}ms"
                    )

                    if verbose:
                        outcome_symbol = "✓" if test_passed else "✗"
                        console.print(
                            f"{outcome_symbol} [{idx:2d}] {scenario.id:20s} "
                            f"Expected: {expected_outcome:4s} → Actual: {actual_outcome:4s} "
                            f"({duration_ms:.0f}ms)"
                        )

                except Exception as exc:
                    duration_ms = (time.perf_counter() - scenario_start_time) * 1000
                    console.print(
                        f"[red]✗ Scenario {scenario.id} encountered unexpected error:[/red] {exc}"
                    )
                    test_result = TestResult(
                        id=scenario.id,
                        test_name=scenario.name,
                        suite_name=f"{environment.upper()} - {', '.join(types_to_run).upper()} Tests",
                        passed=False,
                        duration_ms=duration_ms,
                        page_url=page.url,
                        error=str(exc),
                    )
                    test_results.append(test_result)

                finally:
                    await context.close()
                    await browser.close()

        # Calculate suite metrics
        suite_duration_ms = (time.perf_counter() - suite_start_time) * 1000
        total_tests = len(test_results)
        passed_tests = sum(1 for r in test_results if r.passed)
        failed_tests = total_tests - passed_tests
        pass_rate = (passed_tests / total_tests * 100) if total_tests > 0 else 0

        # Print progress table
        console.print(progress_table)

        # Create SuiteResult
        suite_result = SuiteResult(
            run_id=f"{environment}_tests",
            suite_name=f"{environment.upper()} - {', '.join(types_to_run).upper()} Test Suite",
            total=total_tests,
            passed=passed_tests,
            failed=failed_tests,
            skipped=0,
            pass_rate=pass_rate,
            duration_ms=suite_duration_ms,
            results=test_results,
        )

        # Print summary
        rate_style = "green" if pass_rate >= 90 else "yellow" if pass_rate >= 70 else "red"
        console.print(Panel(
            f"[bold]Test Summary[/bold]\n"
            f"Environment: [cyan]{environment.upper()}[/cyan]\n"
            f"Test Types: [cyan]{', '.join(types_to_run).upper()}[/cyan]\n"
            f"Total: [cyan]{total_tests}[/cyan]\n"
            f"Passed: [green]{passed_tests}[/green]\n"
            f"Failed: [red]{failed_tests}[/red]\n"
            f"Pass Rate: [{rate_style}]{pass_rate:.1f}%[/{rate_style}]\n"
            f"Duration: [yellow]{suite_duration_ms:.0f}ms[/yellow]",
            title="Suite Results"
        ))

        # Generate reports if requested
        if report:
            from reporting.report_generator import ReportGenerator
            rgen = ReportGenerator(settings)
            paths = await rgen.generate_all(suite_result)
            console.print("\n[green]Reports generated:[/green]")
            for p in paths:
                console.print(f"  [cyan]{p}[/cyan]")

    try:
        asyncio.run(_run())
    except Exception as exc:
        console.print(f"[red]Error:[/red] {exc}")
        raise SystemExit(1)


@cli.command("verify-login-suite")
@click.option("--report", is_flag=True, help="Generate reports (HTML, JSON, PDF)")
@click.option("--verbose", "-v", is_flag=True, help="Show detailed scenario output")
@click.pass_context
def verify_login_suite(ctx, report: bool, verbose: bool) -> None:
    """Run comprehensive login test suite with positive and negative scenarios."""
    settings = ctx.obj["settings"]

    async def _run():
        from Pages.workpulse_login_page import WorkpulseLoginPage
        from core.exceptions import ConfigurationError
        from core.test_runner import TestResult, SuiteResult, StepResult
        from playwright.async_api import async_playwright
        from tests.login_scenarios import ALL_SCENARIOS
        import time

        if not settings.login_url:
            raise ConfigurationError("LOGIN_URL is missing.")

        console.print(Panel(
            f"[bold blue]Login Test Suite[/bold blue]\n"
            f"URL: [cyan]{settings.login_url}[/cyan]\n"
            f"Browser: [yellow]{settings.browser}[/yellow]\n"
            f"Headless: [yellow]{settings.headless}[/yellow]\n"
            f"Scenarios: [yellow]{len(ALL_SCENARIOS)}[/yellow]",
            title="Comprehensive Login Testing"
        ))

        suite_start_time = time.perf_counter()
        test_results = []

        # Progress table
        progress_table = Table(title="Scenario Execution Progress")
        progress_table.add_column("#", style="dim", width=4)
        progress_table.add_column("ID", style="cyan", width=15)
        progress_table.add_column("Name", style="white")
        progress_table.add_column("Expected", width=10)
        progress_table.add_column("Result", width=10)
        progress_table.add_column("Status", width=10)
        progress_table.add_column("Duration", width=10)

        async with async_playwright() as p:
            browser_type = getattr(p, settings.browser, None)
            if browser_type is None:
                raise ConfigurationError(f"Unsupported browser: {settings.browser}")

            for idx, scenario in enumerate(ALL_SCENARIOS, 1):
                browser = await browser_type.launch(headless=settings.headless)
                context = await browser.new_context()
                page = await context.new_page()

                scenario_start_time = time.perf_counter()
                test_result = None

                try:
                    login_page = WorkpulseLoginPage(page, settings)
                    await login_page.open()

                    # Determine expected outcome
                    expected_outcome = "PASS" if scenario.should_pass else "FAIL"
                    actual_outcome = None
                    error_msg = None

                    try:
                        # Attempt login with scenario credentials
                        await login_page.login(
                            scenario.username,
                            scenario.password,
                            scenario.access_id if scenario.access_id else ""
                        )
                        await login_page.assert_login_success()
                        actual_outcome = "PASS"
                        test_passed = scenario.should_pass  # Correct if we expected success
                    except Exception as login_exc:
                        actual_outcome = "FAIL"
                        error_msg = str(login_exc)
                        # For negative tests, if we expected failure, mark as correct
                        test_passed = not scenario.should_pass

                    duration_ms = (time.perf_counter() - scenario_start_time) * 1000

                    # Create TestResult
                    test_result = TestResult(
                        id=scenario.id,
                        test_name=scenario.name,
                        suite_name="Login Test Suite",
                        passed=test_passed,
                        duration_ms=duration_ms,
                        page_url=page.url,
                        error=error_msg,
                    )
                    test_result.steps.append(StepResult(
                        step_number=1,
                        action="navigate",
                        locator=settings.login_url,
                        description=f"Navigate to login page",
                        passed=True,
                        duration_ms=0,
                    ))
                    test_result.steps.append(StepResult(
                        step_number=2,
                        action="login",
                        locator="form",
                        description=f"{scenario.description}",
                        passed=test_passed,
                        duration_ms=duration_ms,
                    ))

                    test_results.append(test_result)

                    # Add row to progress table
                    status_color = "green" if test_passed else "red"
                    progress_table.add_row(
                        str(idx),
                        scenario.id,
                        scenario.name[:30],
                        expected_outcome,
                        actual_outcome,
                        f"[{status_color}]{'✓ PASS' if test_passed else '✗ FAIL'}[/{status_color}]",
                        f"{duration_ms:.0f}ms"
                    )

                    if verbose:
                        outcome_symbol = "✓" if test_passed else "✗"
                        console.print(
                            f"{outcome_symbol} [{idx:2d}] {scenario.id:15s} "
                            f"Expected: {expected_outcome:4s} → Actual: {actual_outcome:4s} "
                            f"({duration_ms:.0f}ms)"
                        )

                except Exception as exc:
                    duration_ms = (time.perf_counter() - scenario_start_time) * 1000
                    console.print(
                        f"[red]✗ Scenario {scenario.id} encountered unexpected error:[/red] {exc}"
                    )
                    test_result = TestResult(
                        id=scenario.id,
                        test_name=scenario.name,
                        suite_name="Login Test Suite",
                        passed=False,
                        duration_ms=duration_ms,
                        page_url=page.url,
                        error=str(exc),
                    )
                    test_results.append(test_result)

                finally:
                    await context.close()
                    await browser.close()

        # Calculate suite metrics
        suite_duration_ms = (time.perf_counter() - suite_start_time) * 1000
        total_tests = len(test_results)
        passed_tests = sum(1 for r in test_results if r.passed)
        failed_tests = total_tests - passed_tests
        pass_rate = (passed_tests / total_tests * 100) if total_tests > 0 else 0

        # Print progress table
        console.print(progress_table)

        # Create SuiteResult
        suite_result = SuiteResult(
            run_id="login_suite",
            suite_name="Comprehensive Login Test Suite",
            total=total_tests,
            passed=passed_tests,
            failed=failed_tests,
            skipped=0,
            pass_rate=pass_rate,
            duration_ms=suite_duration_ms,
            results=test_results,
        )

        # Print summary
        rate_style = "green" if pass_rate >= 90 else "yellow" if pass_rate >= 70 else "red"
        console.print(Panel(
            f"[bold]Test Summary[/bold]\n"
            f"Total: [cyan]{total_tests}[/cyan]\n"
            f"Passed: [green]{passed_tests}[/green]\n"
            f"Failed: [red]{failed_tests}[/red]\n"
            f"Pass Rate: [{rate_style}]{pass_rate:.1f}%[/{rate_style}]\n"
            f"Duration: [yellow]{suite_duration_ms:.0f}ms[/yellow]",
            title="Suite Results"
        ))

        # Generate reports if requested
        if report:
            from reporting.report_generator import ReportGenerator
            rgen = ReportGenerator(settings)
            paths = await rgen.generate_all(suite_result)
            console.print("\n[green]Reports generated:[/green]")
            for p in paths:
                console.print(f"  [cyan]{p}[/cyan]")

    try:
        asyncio.run(_run())
    except Exception as exc:
        console.print(f"[red]Error:[/red] {exc}")
        raise SystemExit(1)


# ── verify-people-tasks ────────────────────────────────────────────────────

@cli.command("verify-people-tasks")
@click.option("-e", "--environment", default="opssite",
              type=click.Choice(["opssite", "devsite", "staging", "production"]),
              help="Test environment (default: opssite)")
@click.option("-t", "--test-type", default="smoke",
              type=click.Choice(["smoke", "functionality", "ui", "search", "comprehensive"]),
              help="Type of tests to run")
@click.option("--report", is_flag=True, help="Generate multi-format reports")
@click.option("--verbose", "-v", is_flag=True, help="Show detailed output")
@click.pass_context
def verify_people_tasks(ctx, environment: str, test_type: str, report: bool, verbose: bool) -> None:
    """Verify People Application - Tasks Screen functionality.

    Tests the Tasks listing screen in the People application including:
    - Tab navigation (My Tasks, Team Tasks)
    - Tab management (Todo, Completed, Pickup)
    - Filter functionality
    - Create Task operations
    - Search functionality
    - UI/UX verification (alignment, fonts, styling)

    Examples:
        # Quick smoke test
        python cli.py verify-people-tasks -e opssite --report

        # Full functionality testing
        python cli.py verify-people-tasks -e opssite -t functionality --report --verbose

        # UI/styling verification
        python cli.py verify-people-tasks -e devsite -t ui --report

        # Comprehensive testing
        python cli.py verify-people-tasks -e opssite -t comprehensive --report --verbose
    """
    settings = ctx.obj["settings"]

    async def _run():
        from Pages.workpulse_login_page import WorkpulseLoginPage
        from tests.people_tasks_tests import PeopleTasksTestRunner
        from tests.people_tasks_scenarios import (
            SMOKE_SCENARIOS,
            FUNCTIONALITY_TESTS,
            UI_TESTS,
            SEARCH_TESTS,
            ALL_SCENARIOS,
        )
        from playwright.async_api import async_playwright
        import time

        # Get credentials for environment
        creds = settings.get_credentials_for_environment(environment)

        if not creds["url"]:
            raise ValueError(f"URL not configured for {environment}")
        if not creds["username"]:
            raise ValueError(f"Username not configured for {environment}")
        if not creds["password"]:
            raise ValueError(f"Password not configured for {environment}")

        print("\n" + "="*80)
        print("People Application - Tasks Screen Testing")
        print("="*80)
        print(f"Environment: {environment.upper()}")
        print(f"Test Type:   {test_type.upper()}")
        print(f"URL:         {creds['url']}")
        print("="*80 + "\n")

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

        print(f"Will execute {len(scenarios)} scenarios\n")

        async with async_playwright() as p:
            browser = await p.chromium.launch(
                headless=settings.headless,
                slow_mo=settings.slow_motion_ms
            )
            context = await browser.new_context()
            page = await context.new_page()

            try:
                # First, login to the application
                print("1. Logging in...")
                login_page = WorkpulseLoginPage(page, settings)
                await login_page.open(url=creds["url"])
                await login_page.login(
                    creds["username"],
                    creds["password"],
                    creds.get("accessid", "")
                )
                await login_page.assert_login_success()
                print("   Successfully logged in\n")

                # Then run the People Tasks tests
                print("2. Running People Tasks tests...\n")
                runner = PeopleTasksTestRunner(page, settings)
                suite_result = await runner.run_all_scenarios(scenarios)

                # Generate reports if requested
                if report:
                    print("3. Generating reports...")
                    from reporting.report_generator import ReportGenerator
                    rgen = ReportGenerator(settings)
                    paths = await rgen.generate_all(suite_result)
                    print("   Reports generated:")
                    for report_path in paths:
                        print(f"   - {report_path}")
                    print()

            except Exception as e:
                print(f"\nError: {e}")
                import traceback
                traceback.print_exc()
                raise

            finally:
                await context.close()
                await browser.close()

    try:
        asyncio.run(_run())
    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1)


if __name__ == "__main__":
    cli()
