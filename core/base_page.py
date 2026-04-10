"""Base Page Object — the common class all page objects inherit from."""

import logging
from typing import Any, List, Optional

from playwright.async_api import Page, Locator, expect

from config.settings import Settings
from core.element_finder import ElementFinder
from core.screenshot_manager import ScreenshotManager
from core.exceptions import (
    AssertionFailedError, NavigationError, TestExecutionError, ElementNotFoundError,
)
from utils.wait_strategies import WaitStrategies

logger = logging.getLogger(__name__)


class BasePage:
    """Base class for all Page Objects in the framework.

    Provides a rich set of reusable actions — click, type, navigate,
    assert, drag-drop, file upload, and more — all with built-in logging,
    error handling, and optional screenshot capture on failure.

    Usage:
        class LoginPage(BasePage):
            async def login(self, username: str, password: str) -> None:
                await self.type("#username", username)
                await self.type("#password", password)
                await self.click("button[type=submit]")

    Args:
        page: Active Playwright page.
        settings: Framework settings instance.
    """

    def __init__(self, page: Page, settings: Settings) -> None:
        self.page = page
        self.settings = settings
        self.finder = ElementFinder(page, settings)
        self.screenshot = ScreenshotManager(settings)
        self.waits = WaitStrategies(page, settings)
        self._step_count = 0

    # ── Navigation ────────────────────────────────────────────────────────────

    async def navigate(self, url: str, wait_until: str = "networkidle") -> None:
        """Navigate to a URL and wait for the page to load.

        Args:
            url: Absolute URL or path relative to base_url.
            wait_until: Load event: networkidle, load, domcontentloaded.
        """
        if not url.startswith("http") and self.settings.base_url:
            url = self.settings.base_url.rstrip("/") + "/" + url.lstrip("/")
        try:
            logger.info(f"Navigating to: {url}")
            response = await self.page.goto(url, wait_until=wait_until)
            if response and response.status >= 400:
                raise NavigationError(
                    f"Navigation returned HTTP {response.status}", url=url
                )
        except NavigationError:
            raise
        except Exception as exc:
            raise NavigationError(f"Navigation failed: {exc}", url=url) from exc

    async def reload(self) -> None:
        """Reload the current page."""
        await self.page.reload(wait_until="networkidle")

    async def go_back(self) -> None:
        """Navigate to the previous page in history."""
        await self.page.go_back(wait_until="networkidle")

    @property
    def url(self) -> str:
        """Current page URL."""
        return self.page.url

    async def get_title(self) -> str:
        """Return the current page title."""
        return await self.page.title()

    # ── Element Actions ───────────────────────────────────────────────────────

    async def click(
        self,
        locator: str,
        timeout: Optional[int] = None,
        force: bool = False,
        double_click: bool = False,
    ) -> None:
        """Click an element.

        Args:
            locator: CSS, XPath, or Playwright selector.
            timeout: Override default timeout.
            force: Skip actionability checks.
            double_click: Perform a double-click.
        """
        self._log_step(f"Click: {locator!r}")
        timeout = timeout or self.settings.element_timeout
        try:
            element = self.page.locator(locator).first
            if double_click:
                await element.dblclick(timeout=timeout, force=force)
            else:
                await element.click(timeout=timeout, force=force)
        except Exception as exc:
            await self._handle_action_error("click", locator, exc)

    async def type(
        self,
        locator: str,
        text: str,
        clear_first: bool = True,
        delay: int = 0,
    ) -> None:
        """Type text into an input element.

        Args:
            locator: Element selector.
            text: Text to type.
            clear_first: Clear existing content before typing.
            delay: Delay between keystrokes in milliseconds.
        """
        self._log_step(f"Type into {locator!r}: '{text[:30]}...' " if len(text) > 30 else f"Type into {locator!r}: '{text}'")
        try:
            element = self.page.locator(locator).first
            await element.wait_for(state="visible", timeout=self.settings.element_timeout)
            if clear_first:
                await element.clear()
            await element.type(text, delay=delay)
        except Exception as exc:
            await self._handle_action_error("type", locator, exc)

    async def fill(self, locator: str, value: str) -> None:
        """Fill an input field instantly (no key-by-key simulation).

        Args:
            locator: Element selector.
            value: Value to fill in.
        """
        self._log_step(f"Fill {locator!r} = '{value}'")
        try:
            await self.page.locator(locator).first.fill(value)
        except Exception as exc:
            await self._handle_action_error("fill", locator, exc)

    async def select_option(self, locator: str, value: str) -> None:
        """Select an option from a <select> dropdown.

        Args:
            locator: Selector for the <select> element.
            value: Option value, label, or index to select.
        """
        self._log_step(f"Select '{value}' in {locator!r}")
        try:
            await self.page.locator(locator).first.select_option(value)
        except Exception as exc:
            await self._handle_action_error("select_option", locator, exc)

    async def check(self, locator: str) -> None:
        """Check a checkbox or radio button.

        Args:
            locator: Selector for the checkbox/radio element.
        """
        self._log_step(f"Check: {locator!r}")
        try:
            await self.page.locator(locator).first.check()
        except Exception as exc:
            await self._handle_action_error("check", locator, exc)

    async def uncheck(self, locator: str) -> None:
        """Uncheck a checkbox.

        Args:
            locator: Selector for the checkbox.
        """
        self._log_step(f"Uncheck: {locator!r}")
        try:
            await self.page.locator(locator).first.uncheck()
        except Exception as exc:
            await self._handle_action_error("uncheck", locator, exc)

    async def hover(self, locator: str) -> None:
        """Hover the mouse over an element.

        Args:
            locator: Element selector.
        """
        self._log_step(f"Hover: {locator!r}")
        try:
            await self.page.locator(locator).first.hover()
        except Exception as exc:
            await self._handle_action_error("hover", locator, exc)

    async def drag_and_drop(self, source: str, target: str) -> None:
        """Drag an element to another element.

        Args:
            source: Selector for the element to drag.
            target: Selector for the drop target.
        """
        self._log_step(f"Drag {source!r} -> {target!r}")
        try:
            await self.page.drag_and_drop(source, target)
        except Exception as exc:
            await self._handle_action_error("drag_and_drop", source, exc)

    async def upload_file(self, locator: str, file_path: str) -> None:
        """Upload a file via a file input element.

        Args:
            locator: File input selector.
            file_path: Absolute or relative path to the file.
        """
        self._log_step(f"Upload file '{file_path}' to {locator!r}")
        try:
            await self.page.locator(locator).first.set_input_files(file_path)
        except Exception as exc:
            await self._handle_action_error("upload_file", locator, exc)

    async def press_key(self, key: str) -> None:
        """Press a keyboard key.

        Args:
            key: Key name (Enter, Escape, Tab, ArrowDown, etc.).
        """
        self._log_step(f"Press key: {key}")
        await self.page.keyboard.press(key)

    async def scroll_to(self, locator: str) -> None:
        """Scroll an element into view.

        Args:
            locator: Element selector.
        """
        await self.page.locator(locator).first.scroll_into_view_if_needed()

    async def scroll_to_bottom(self) -> None:
        """Scroll to the bottom of the page."""
        await self.page.evaluate("window.scrollTo(0, document.body.scrollHeight)")

    # ── Reading Values ────────────────────────────────────────────────────────

    async def get_text(self, locator: str) -> str:
        """Get visible text content of an element.

        Args:
            locator: Element selector.

        Returns:
            Visible text as a string.
        """
        try:
            return (await self.page.locator(locator).first.text_content() or "").strip()
        except Exception as exc:
            await self._handle_action_error("get_text", locator, exc)
            return ""

    async def get_value(self, locator: str) -> str:
        """Get the current value of an input element.

        Args:
            locator: Input element selector.

        Returns:
            Input value string.
        """
        return await self.page.locator(locator).first.input_value()

    async def get_attribute(self, locator: str, attribute: str) -> Optional[str]:
        """Get a specific HTML attribute from an element.

        Args:
            locator: Element selector.
            attribute: Attribute name.

        Returns:
            Attribute value or None.
        """
        return await self.page.locator(locator).first.get_attribute(attribute)

    async def get_all_text(self, locator: str) -> List[str]:
        """Get text content of all matching elements.

        Args:
            locator: CSS or XPath selector.

        Returns:
            List of text strings.
        """
        return await self.page.locator(locator).all_text_contents()

    async def count_elements(self, locator: str) -> int:
        """Count how many elements match a locator.

        Args:
            locator: Element selector.

        Returns:
            Number of matching elements.
        """
        return await self.page.locator(locator).count()

    # ── Assertions ────────────────────────────────────────────────────────────

    async def assert_visible(self, locator: str, timeout: Optional[int] = None) -> None:
        """Assert that an element is visible on the page.

        Args:
            locator: Element selector.
            timeout: Assertion timeout in ms.
        """
        timeout = timeout or self.settings.element_timeout
        try:
            await expect(self.page.locator(locator).first).to_be_visible(timeout=timeout)
        except Exception as exc:
            raise AssertionFailedError(
                f"Element not visible: {locator!r}",
                expected="visible",
                actual="not visible",
            ) from exc

    async def assert_not_visible(self, locator: str, timeout: Optional[int] = None) -> None:
        """Assert that an element is NOT visible."""
        timeout = timeout or self.settings.element_timeout
        try:
            await expect(self.page.locator(locator).first).to_be_hidden(timeout=timeout)
        except Exception as exc:
            raise AssertionFailedError(
                f"Element should not be visible: {locator!r}",
                expected="hidden",
                actual="visible",
            ) from exc

    async def assert_text(self, locator: str, expected: str, exact: bool = False) -> None:
        """Assert an element contains or equals expected text.

        Args:
            locator: Element selector.
            expected: Expected text content.
            exact: If True, must be exact match.
        """
        actual = await self.get_text(locator)
        if exact:
            matches = actual == expected
        else:
            matches = expected.lower() in actual.lower()
        if not matches:
            raise AssertionFailedError(
                f"Text assertion failed for {locator!r}",
                expected=expected,
                actual=actual,
            )

    async def assert_url_contains(self, fragment: str) -> None:
        """Assert the current URL contains a specific fragment.

        Args:
            fragment: URL substring to look for.
        """
        if fragment not in self.page.url:
            raise AssertionFailedError(
                "URL assertion failed",
                expected=fragment,
                actual=self.page.url,
            )

    async def assert_title(self, expected: str, exact: bool = False) -> None:
        """Assert the page title matches expected value.

        Args:
            expected: Expected page title.
            exact: If True, must be exact match.
        """
        actual = await self.get_title()
        matches = actual == expected if exact else expected.lower() in actual.lower()
        if not matches:
            raise AssertionFailedError(
                "Title assertion failed", expected=expected, actual=actual
            )

    async def assert_checked(self, locator: str) -> None:
        """Assert a checkbox is checked."""
        await expect(self.page.locator(locator).first).to_be_checked()

    async def assert_enabled(self, locator: str) -> None:
        """Assert an element is enabled (not disabled)."""
        await expect(self.page.locator(locator).first).to_be_enabled()

    async def assert_count(self, locator: str, expected_count: int) -> None:
        """Assert the number of elements matching a locator.

        Args:
            locator: Element selector.
            expected_count: Expected number of matches.
        """
        actual = await self.count_elements(locator)
        if actual != expected_count:
            raise AssertionFailedError(
                f"Count assertion failed for {locator!r}",
                expected=str(expected_count),
                actual=str(actual),
            )

    # ── Dialogs / Alerts ──────────────────────────────────────────────────────

    async def accept_dialog(self) -> None:
        """Auto-accept the next browser dialog (alert/confirm/prompt)."""
        self.page.on("dialog", lambda d: d.accept())

    async def dismiss_dialog(self) -> None:
        """Auto-dismiss the next browser dialog."""
        self.page.on("dialog", lambda d: d.dismiss())

    # ── JavaScript ────────────────────────────────────────────────────────────

    async def execute_script(self, script: str, *args: Any) -> Any:
        """Execute JavaScript in the browser context.

        Args:
            script: JavaScript code or expression.
            *args: Arguments passed to the script.

        Returns:
            Script return value.
        """
        return await self.page.evaluate(script, *args)

    async def wait_for_ajax(self) -> None:
        """Wait until all pending AJAX/fetch requests complete."""
        await self.page.wait_for_load_state("networkidle")

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _log_step(self, message: str) -> None:
        self._step_count += 1
        logger.info(f"Step {self._step_count:02d}: {message}")

    async def _handle_action_error(
        self, action: str, locator: str, exc: Exception
    ) -> None:
        screenshot_path = await self.screenshot.capture_on_failure(
            self.page, f"{action}_{locator[:30]}"
        )
        raise TestExecutionError(
            f"Action '{action}' failed on {locator!r}: {exc}",
            step=action,
            screenshot_path=screenshot_path or "",
        ) from exc
