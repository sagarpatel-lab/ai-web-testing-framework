"""Browser lifecycle management — launch, context, page creation."""

import logging
from typing import Optional

from playwright.async_api import (
    Browser, BrowserContext, Page, Playwright,
    async_playwright,
)

from config.settings import Settings
from core.exceptions import BrowserError

logger = logging.getLogger(__name__)


class BrowserManager:
    """Manages the Playwright browser lifecycle.

    Supports Chromium, Firefox, and WebKit. Handles context isolation,
    viewport configuration, user-agent spoofing, and graceful teardown.

    Args:
        settings: Framework settings instance.
    """

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._playwright: Optional[Playwright] = None
        self._browser: Optional[Browser] = None
        self._context: Optional[BrowserContext] = None

    async def launch(self) -> None:
        """Launch the configured browser."""
        try:
            self._playwright = await async_playwright().start()
            browser_type = self.settings.browser.lower()
            launch_kwargs = {
                "headless": self.settings.headless,
                "slow_mo": self.settings.slow_mo,
            }
            if browser_type == "chromium":
                self._browser = await self._playwright.chromium.launch(**launch_kwargs)
            elif browser_type == "firefox":
                self._browser = await self._playwright.firefox.launch(**launch_kwargs)
            elif browser_type == "webkit":
                self._browser = await self._playwright.webkit.launch(**launch_kwargs)
            else:
                raise BrowserError(
                    f"Unsupported browser: '{browser_type}'. Choose chromium, firefox, or webkit."
                )
            logger.info(f"Browser launched: {browser_type} headless={self.settings.headless}")
        except BrowserError:
            raise
        except Exception as exc:
            raise BrowserError(f"Failed to launch browser: {exc}") from exc

    async def new_context(self, **kwargs) -> BrowserContext:
        """Create an isolated browser context.

        Args:
            **kwargs: Extra Playwright context options (e.g. storage_state).

        Returns:
            A new isolated ``BrowserContext``.
        """
        if not self._browser:
            raise BrowserError("Browser not launched — call launch() first")
        context_options = {
            "viewport": self.settings.viewport,
            "ignore_https_errors": True,
            **kwargs,
        }
        self._context = await self._browser.new_context(**context_options)
        self._context.set_default_timeout(self.settings.element_timeout)
        self._context.set_default_navigation_timeout(self.settings.page_load_timeout)
        logger.debug("New browser context created")
        return self._context

    async def new_page(self, context: Optional[BrowserContext] = None) -> Page:
        """Open a new page/tab.

        Args:
            context: Browser context to use.  Falls back to the active context.

        Returns:
            A new Playwright ``Page`` object.
        """
        ctx = context or self._context
        if not ctx:
            ctx = await self.new_context()
        page = await ctx.new_page()
        logger.debug("New page created")
        return page

    async def close(self) -> None:
        """Close the browser and Playwright instance."""
        if self._context:
            await self._context.close()
        if self._browser:
            await self._browser.close()
        if self._playwright:
            await self._playwright.stop()
        logger.info("Browser closed")

    async def __aenter__(self) -> "BrowserManager":
        await self.launch()
        return self

    async def __aexit__(self, *_) -> None:
        await self.close()
