"""Smart wait strategies for stable, flake-free tests."""

import asyncio
import logging
from typing import Callable, Optional

from playwright.async_api import Page

from config.settings import Settings

logger = logging.getLogger(__name__)


class WaitStrategies:
    """Collection of intelligent wait strategies.

    Args:
        page: Active Playwright page.
        settings: Framework settings instance.
    """

    def __init__(self, page: Page, settings: Settings) -> None:
        self.page = page
        self.settings = settings

    async def for_element(self, locator: str, state: str = "visible", timeout: Optional[int] = None) -> None:
        """Wait for an element to reach a specific state.

        Args:
            locator: CSS or XPath selector.
            state: One of: attached, detached, visible, hidden.
            timeout: Override timeout in ms.
        """
        timeout = timeout or self.settings.element_timeout
        await self.page.locator(locator).first.wait_for(state=state, timeout=timeout)

    async def for_url(self, url_fragment: str, timeout: Optional[int] = None) -> None:
        """Wait until the page URL contains a specific fragment.

        Args:
            url_fragment: Substring expected in the URL.
            timeout: Max wait time in ms.
        """
        timeout = timeout or self.settings.page_load_timeout
        await self.page.wait_for_url(f"**{url_fragment}**", timeout=timeout)

    async def for_text(self, text: str, timeout: Optional[int] = None) -> None:
        """Wait until specific text appears anywhere on the page.

        Args:
            text: Text to wait for.
            timeout: Max wait time in ms.
        """
        timeout = timeout or self.settings.element_timeout
        await self.page.locator(f"text={text}").first.wait_for(
            state="visible", timeout=timeout
        )

    async def for_network_idle(self, timeout: Optional[int] = None) -> None:
        """Wait until there are no active network requests.

        Args:
            timeout: Max wait time in ms.
        """
        timeout = timeout or self.settings.page_load_timeout
        await self.page.wait_for_load_state("networkidle", timeout=timeout)

    async def for_navigation(self, timeout: Optional[int] = None) -> None:
        """Wait for the page to finish navigating.

        Args:
            timeout: Max wait time in ms.
        """
        timeout = timeout or self.settings.page_load_timeout
        await self.page.wait_for_load_state("domcontentloaded", timeout=timeout)

    async def for_condition(
        self,
        condition_fn: Callable,
        timeout: Optional[int] = None,
        poll_interval: int = 500,
    ) -> bool:
        """Poll a custom condition function until it returns True.

        Args:
            condition_fn: An async or sync callable returning True/False.
            timeout: Max wait time in ms.
            poll_interval: How often to check in ms.

        Returns:
            True when the condition is met; False if it times out.
        """
        timeout = timeout or self.settings.element_timeout
        elapsed = 0
        while elapsed < timeout:
            try:
                result = condition_fn()
                if asyncio.iscoroutine(result):
                    result = await result
                if result:
                    return True
            except Exception:
                pass
            await asyncio.sleep(poll_interval / 1000)
            elapsed += poll_interval
        logger.warning(f"Condition not met within {timeout}ms")
        return False

    async def for_element_count(
        self, locator: str, count: int, timeout: Optional[int] = None
    ) -> None:
        """Wait until the number of matching elements equals the expected count.

        Args:
            locator: Element selector.
            count: Expected element count.
            timeout: Max wait time in ms.
        """
        from playwright.async_api import expect
        timeout = timeout or self.settings.element_timeout
        await expect(self.page.locator(locator)).to_have_count(count, timeout=timeout)

    async def for_element_value(
        self, locator: str, value: str, timeout: Optional[int] = None
    ) -> None:
        """Wait until an input element has a specific value.

        Args:
            locator: Input element selector.
            value: Expected value string.
            timeout: Max wait time in ms.
        """
        from playwright.async_api import expect
        timeout = timeout or self.settings.element_timeout
        await expect(self.page.locator(locator).first).to_have_value(value, timeout=timeout)

    async def sleep(self, milliseconds: int) -> None:
        """Explicit sleep — use sparingly, prefer event-based waits.

        Args:
            milliseconds: Time to wait.
        """
        await asyncio.sleep(milliseconds / 1000)
