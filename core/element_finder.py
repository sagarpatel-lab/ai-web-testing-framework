"""Smart element finder with multiple fallback strategies."""

import logging
from typing import Any, List, Optional, Tuple

from playwright.async_api import Page, Locator

from config.settings import Settings
from core.exceptions import ElementNotFoundError, LocatorError

logger = logging.getLogger(__name__)

# Locator strategy priority order
STRATEGIES = [
    "data-testid",   # Best practice attribute
    "aria-label",    # Accessibility label
    "role",          # ARIA role
    "text",          # Visible text
    "css",           # CSS selector
    "xpath",         # XPath expression
    "placeholder",   # Input placeholder
    "title",         # Title attribute
]


class ElementFinder:
    """Finds web elements using multiple strategies with intelligent fallback.

    Args:
        page: Active Playwright page.
        settings: Framework settings instance.
    """

    def __init__(self, page: Page, settings: Settings) -> None:
        self.page = page
        self.settings = settings

    async def find(
        self,
        locator: str,
        strategy: str = "auto",
        timeout: Optional[int] = None,
        visible_only: bool = True,
    ) -> Locator:
        """Find an element using the specified strategy.

        Args:
            locator: Selector string or descriptive text.
            strategy: Strategy hint: auto, css, xpath, text, role, data-testid.
            timeout: Override default element timeout.
            visible_only: Only match visible elements.

        Returns:
            Playwright ``Locator`` for the matched element.

        Raises:
            ElementNotFoundError: If the element cannot be found.
        """
        timeout = timeout or self.settings.element_timeout
        detected = strategy if strategy != "auto" else self._detect_strategy(locator)

        try:
            element = self._build_locator(locator, detected)
            if visible_only:
                element = element.filter(has=self.page.locator(":visible"))
            await element.first.wait_for(timeout=timeout, state="attached")
            logger.debug(f"Element found: strategy={detected} locator={locator!r}")
            return element
        except Exception as exc:
            raise ElementNotFoundError(
                f"Element not found: {locator!r} (strategy={detected}): {exc}",
                locator=locator,
                page_url=self.page.url,
            ) from exc

    async def find_all(self, locator: str, strategy: str = "auto") -> List[Locator]:
        """Find all matching elements.

        Args:
            locator: Selector string.
            strategy: Strategy hint.

        Returns:
            List of matched ``Locator`` instances.
        """
        detected = strategy if strategy != "auto" else self._detect_strategy(locator)
        element = self._build_locator(locator, detected)
        count = await element.count()
        return [element.nth(i) for i in range(count)]

    async def find_by_text(self, text: str, exact: bool = False) -> Locator:
        """Find element containing specific text.

        Args:
            text: Visible text to search for.
            exact: If True, match must be exact.

        Returns:
            Matching ``Locator``.
        """
        locator = self.page.get_by_text(text, exact=exact)
        await locator.first.wait_for(state="attached", timeout=self.settings.element_timeout)
        return locator

    async def find_by_role(
        self, role: str, name: Optional[str] = None, exact: bool = False
    ) -> Locator:
        """Find element by ARIA role.

        Args:
            role: ARIA role name (button, link, textbox, etc.).
            name: Optional accessible name filter.
            exact: If True, name match is exact.

        Returns:
            Matching ``Locator``.
        """
        kwargs = {}
        if name:
            kwargs["name"] = name
            kwargs["exact"] = exact
        locator = self.page.get_by_role(role, **kwargs)
        await locator.first.wait_for(state="attached", timeout=self.settings.element_timeout)
        return locator

    async def find_by_label(self, label: str) -> Locator:
        """Find input element by its associated label text.

        Args:
            label: Label text associated with the input.

        Returns:
            Matching ``Locator``.
        """
        locator = self.page.get_by_label(label)
        await locator.first.wait_for(state="attached", timeout=self.settings.element_timeout)
        return locator

    async def find_by_placeholder(self, placeholder: str) -> Locator:
        """Find input by placeholder text.

        Args:
            placeholder: Placeholder attribute value.

        Returns:
            Matching ``Locator``.
        """
        locator = self.page.get_by_placeholder(placeholder)
        await locator.first.wait_for(state="attached", timeout=self.settings.element_timeout)
        return locator

    async def is_visible(self, locator: str, timeout: int = 3000) -> bool:
        """Check if an element is visible without raising.

        Args:
            locator: CSS or XPath selector.
            timeout: Max wait time in ms.

        Returns:
            True if element is visible, False otherwise.
        """
        try:
            element = self.page.locator(locator).first
            await element.wait_for(state="visible", timeout=timeout)
            return True
        except Exception:
            return False

    async def wait_for_visible(self, locator: str, timeout: Optional[int] = None) -> None:
        """Wait until an element becomes visible.

        Args:
            locator: CSS or XPath selector.
            timeout: Max wait time in ms.
        """
        timeout = timeout or self.settings.element_timeout
        await self.page.locator(locator).first.wait_for(state="visible", timeout=timeout)

    async def get_all_interactable(self) -> List[dict]:
        """Extract all interactable elements from the current page.

        Returns:
            List of dicts with tag, text, type, id, class, name, placeholder, aria attributes.
        """
        return await self.page.evaluate("""() => {
            const tags = ['input', 'button', 'a', 'select', 'textarea', '[role]', '[data-testid]'];
            const elements = [];
            document.querySelectorAll(tags.join(',')).forEach(el => {
                const rect = el.getBoundingClientRect();
                if (rect.width === 0 && rect.height === 0) return;
                elements.push({
                    tag: el.tagName.toLowerCase(),
                    text: (el.textContent || '').trim().slice(0, 100),
                    type: el.type || null,
                    id: el.id || null,
                    name: el.name || null,
                    className: el.className || null,
                    placeholder: el.placeholder || null,
                    ariaLabel: el.getAttribute('aria-label'),
                    role: el.getAttribute('role'),
                    dataTestId: el.getAttribute('data-testid'),
                    href: el.href || null,
                    value: el.value || null,
                    x: Math.round(rect.x),
                    y: Math.round(rect.y),
                });
            });
            return elements;
        }""")

    def _detect_strategy(self, locator: str) -> str:
        """Detect the locator strategy from the string format."""
        if locator.startswith("//") or locator.startswith("(//"):
            return "xpath"
        if locator.startswith("xpath="):
            return "xpath"
        if locator.startswith("text="):
            return "text"
        if locator.startswith("role="):
            return "role"
        if "[data-testid=" in locator:
            return "data-testid"
        return "css"

    def _build_locator(self, locator: str, strategy: str) -> Locator:
        """Build a Playwright ``Locator`` from a string and strategy."""
        if strategy == "xpath":
            clean = locator.removeprefix("xpath=")
            return self.page.locator(f"xpath={clean}")
        if strategy == "text":
            clean = locator.removeprefix("text=")
            return self.page.get_by_text(clean, exact=False)
        if strategy == "role":
            clean = locator.removeprefix("role=")
            return self.page.get_by_role(clean)
        # CSS is the default
        return self.page.locator(locator)
