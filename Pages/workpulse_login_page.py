from __future__ import annotations

import logging
from typing import List

from playwright.async_api import Page, TimeoutError as PlaywrightTimeoutError

from config.settings import Settings
from core.exceptions import LoginPageError, SelectorResolutionError

logger = logging.getLogger(__name__)


class WorkpulseLoginPage:
    INVALID_APP_TEXTS = [
        "there is an error determining which application you are signing into",
        "return to the application and try again",
    ]

    DEFAULT_USERNAME_SELECTORS = [
        "input[type='email']",
        "input[name*='email' i]",
        "input[id*='email' i]",
        "input[name*='user' i]",
        "input[id*='user' i]",
        "input[autocomplete='username']",
    ]

    DEFAULT_PASSWORD_SELECTORS = [
        "input[type='password']",
        "input[name*='pass' i]",
        "input[id*='pass' i]",
        "input[autocomplete='current-password']",
    ]

    DEFAULT_ACCESSID_SELECTORS = [
        "input[name*='access' i]",
        "input[id*='access' i]",
        "input[placeholder*='access' i]",
        "input[placeholder*='company' i]",
    ]

    DEFAULT_SUBMIT_SELECTORS = [
        "button[type='submit']",
        "input[type='submit']",
        "button:has-text('Sign In')",
        "button:has-text('Log In')",
        "button:has-text('Login')",
        "[role='button']:has-text('Sign In')",
    ]

    COMMON_LOGIN_ERROR_TEXTS = [
        "invalid",
        "incorrect",
        "authentication failed",
        "try again",
        "unable to sign in",
    ]

    def __init__(self, page: Page, settings: Settings) -> None:
        self.page = page
        self.settings = settings

    async def open(self, url: str | None = None) -> None:
        target = url or self.settings.login_url
        if not target:
            raise LoginPageError("LOGIN_URL is missing.")

        try:
            await self.page.goto(
                target,
                wait_until="domcontentloaded",
                timeout=self.settings.navigation_timeout_ms,
            )
        except PlaywrightTimeoutError as exc:
            raise LoginPageError(f"Navigation timeout while opening login page: {target}") from exc

        await self._assert_not_invalid_workpulse_page()

    async def login(self, username: str, password: str, access_id: str = None) -> None:
        username_locator = await self._resolve_first(
            [self.settings.login_username_selector] + self.DEFAULT_USERNAME_SELECTORS,
            "username",
        )
        password_locator = await self._resolve_first(
            [self.settings.login_password_selector] + self.DEFAULT_PASSWORD_SELECTORS,
            "password",
        )
        submit_locator = await self._resolve_first(
            [self.settings.login_submit_selector] + self.DEFAULT_SUBMIT_SELECTORS,
            "submit button",
        )

        await username_locator.fill(username)
        await password_locator.fill(password)

        # Try to fill Access ID if provided and field exists
        if access_id:
            try:
                accessid_locator = await self._resolve_first(
                    [self.settings.login_accessid_selector] + self.DEFAULT_ACCESSID_SELECTORS,
                    "access id",
                )
                await accessid_locator.fill(access_id)
            except Exception:
                logger.info("Access ID field not found or optional")

        await submit_locator.click()

    async def assert_login_success(self) -> None:
        try:
            await self.page.wait_for_load_state("domcontentloaded", timeout=self.settings.assertion_timeout_ms)
        except Exception:
            pass

        body_text = (await self.page.locator("body").inner_text()).lower()

        if any(msg in body_text for msg in self.INVALID_APP_TEXTS):
            raise LoginPageError(
                "Workpulse returned the invalid-application page instead of a login result. "
                "Use a valid login URL or fresh signin link."
            )

        if self.settings.login_success_url_contains:
            if self.settings.login_success_url_contains in self.page.url:
                return

        if self.settings.login_success_selector:
            locator = self.page.locator(self.settings.login_success_selector)
            if await locator.count() > 0 and await locator.first.is_visible():
                return

        if self.settings.login_success_text:
            locator = self.page.get_by_text(self.settings.login_success_text, exact=False)
            if await locator.count() > 0 and await locator.first.is_visible():
                return

        if any(err in body_text for err in self.COMMON_LOGIN_ERROR_TEXTS):
            raise LoginPageError("Login appears to have failed; an error message is visible on the page.")

        raise LoginPageError(
            "Login success could not be confirmed. "
            "Set LOGIN_SUCCESS_URL_CONTAINS, LOGIN_SUCCESS_SELECTOR, or LOGIN_SUCCESS_TEXT in .env."
        )

    async def _assert_not_invalid_workpulse_page(self) -> None:
        body_text = (await self.page.locator("body").inner_text()).lower()
        if any(msg in body_text for msg in self.INVALID_APP_TEXTS):
            raise LoginPageError(
                "The current Workpulse URL is invalid or expired and is not rendering a login form."
            )

    async def _resolve_first(self, selectors: List[str], label: str):
        cleaned = [s for s in selectors if s and s.strip()]
        for selector in cleaned:
            locator = self.page.locator(selector)
            try:
                if await locator.count() > 0 and await locator.first.is_visible():
                    logger.info("Resolved %s using selector: %s", label, selector)
                    return locator.first
            except Exception:
                continue

        raise SelectorResolutionError(f"Could not resolve {label} selector from candidates: {cleaned}")
