"""
Login Page Object — demonstrates the Page Object pattern using BasePage.

Usage:
    from examples.page_objects.login_page import LoginPage

    async def test_login(page: Page, settings: Settings):
        login = LoginPage(page, settings)
        await login.navigate()
        await login.login("user@example.com", "password")
        assert await login.is_logged_in()
"""
from playwright.async_api import Page

from config.settings import Settings
from core.base_page import BasePage


class LoginPage(BasePage):
    """Page Object for any standard login form.

    Args:
        page: Active Playwright page.
        settings: Framework settings.
        base_url: Base URL of the application.
    """

    # ── Locators ──────────────────────────────────────────────────────────────
    USERNAME_INPUT = "#username"
    PASSWORD_INPUT = "#password"
    SUBMIT_BUTTON = "button[type='submit']"
    SUCCESS_MESSAGE = ".flash.success"
    ERROR_MESSAGE = ".flash.error"
    LOGOUT_LINK = "a[href='/logout']"

    def __init__(self, page: Page, settings: Settings) -> None:
        super().__init__(page, settings)

    async def navigate(self) -> None:
        """Navigate to the login page."""
        await self.navigate_to("/login")

    async def navigate_to(self, path: str) -> None:
        """Navigate to a path relative to base_url."""
        url = self.settings.base_url.rstrip("/") + path
        await self.navigate(url)

    async def login(self, username: str, password: str) -> None:
        """Fill and submit the login form.

        Args:
            username: Login username or email.
            password: Login password.
        """
        await self.fill(self.USERNAME_INPUT, username)
        await self.fill(self.PASSWORD_INPUT, password)
        await self.click(self.SUBMIT_BUTTON)
        await self.waits.for_network_idle()

    async def is_logged_in(self) -> bool:
        """Check if a success message is visible after login.

        Returns:
            True if the success flash message is visible.
        """
        return await self.finder.is_visible(self.SUCCESS_MESSAGE, timeout=5000)

    async def get_error_message(self) -> str:
        """Get the error message text if login failed.

        Returns:
            Error message text or empty string.
        """
        if await self.finder.is_visible(self.ERROR_MESSAGE, timeout=3000):
            return await self.get_text(self.ERROR_MESSAGE)
        return ""

    async def logout(self) -> None:
        """Click the logout link."""
        await self.click(self.LOGOUT_LINK)
        await self.waits.for_network_idle()

    async def is_on_login_page(self) -> bool:
        """Check if currently on the login page."""
        return "login" in self.url
