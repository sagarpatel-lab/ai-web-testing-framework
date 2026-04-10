from __future__ import annotations

from pathlib import Path

import pytest
from playwright.async_api import async_playwright

from config.settings import get_settings
from core.exceptions import ConfigurationError
from Pages.workpulse_login_page import WorkpulseLoginPage


@pytest.mark.asyncio
@pytest.mark.smoke
async def test_login_positive_flow():
    settings = get_settings()

    if not settings.login_url:
        raise ConfigurationError("LOGIN_URL is not configured.")
    if not settings.login_username:
        raise ConfigurationError("LOGIN_USERNAME is not configured.")
    if not settings.login_password:
        raise ConfigurationError("LOGIN_PASSWORD is not configured.")

    artifacts = Path(settings.artifacts_dir)
    artifacts.mkdir(parents=True, exist_ok=True)

    async with async_playwright() as p:
        browser_type = getattr(p, settings.browser, None)
        if browser_type is None:
            raise ConfigurationError(f"Unsupported browser: {settings.browser}")

        browser = await browser_type.launch(headless=settings.headless)
        context = await browser.new_context()
        page = await context.new_page()

        try:
            login_page = WorkpulseLoginPage(page, settings)
            await login_page.open()
            await login_page.login(settings.login_username, settings.login_password)
            await login_page.assert_login_success()
        except Exception:
            await page.screenshot(
                path=str(artifacts / "login_positive_failure.png"),
                full_page=True,
            )
            raise
        finally:
            await context.close()
            await browser.close()
