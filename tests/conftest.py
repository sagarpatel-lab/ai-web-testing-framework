"""Pytest configuration and fixtures for the AI Web Testing Framework."""

import asyncio
import pytest
from playwright.async_api import Page, Browser, BrowserContext, async_playwright

from config.settings import Settings


def pytest_configure(config):
    """Register custom markers."""
    config.addinivalue_line("markers", "smoke: Quick smoke tests")
    config.addinivalue_line("markers", "regression: Full regression suite")
    config.addinivalue_line("markers", "ai_generated: AI-generated test cases")


@pytest.fixture(scope="session")
def settings() -> Settings:
    """Provide framework settings for the test session."""
    return Settings()


@pytest.fixture(scope="session")
def event_loop():
    """Create an event loop for the test session."""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
async def browser(settings: Settings):
    """Launch a browser for the session."""
    async with async_playwright() as pw:
        browser_instance = await pw.chromium.launch(
            headless=settings.headless,
            slow_mo=settings.slow_mo,
        )
        yield browser_instance
        await browser_instance.close()


@pytest.fixture(scope="function")
async def context(browser: Browser, settings: Settings) -> BrowserContext:
    """Create an isolated browser context per test function."""
    ctx = await browser.new_context(
        viewport=settings.viewport,
        ignore_https_errors=True,
    )
    ctx.set_default_timeout(settings.element_timeout)
    yield ctx
    await ctx.close()


@pytest.fixture(scope="function")
async def page(context: BrowserContext) -> Page:
    """Provide a fresh page per test function."""
    pg = await context.new_page()
    yield pg
    await pg.close()


@pytest.fixture(scope="function")
async def base_page(page: Page, settings: Settings):
    """Provide a BasePage instance wrapping the current page."""
    from core.base_page import BasePage
    return BasePage(page, settings)
