"""
Example test: Login Flow using BasePage Page Object pattern.
Tests against the-internet.herokuapp.com — a free public demo app.

Run: pytest examples/login_flow_test.py -v
"""
import pytest
from playwright.async_api import Page, expect


@pytest.mark.smoke
@pytest.mark.asyncio
async def test_login_page_loads(page: Page) -> None:
    """Login page renders with all required form elements."""
    await page.goto("https://the-internet.herokuapp.com/login")
    await expect(page.locator("#username")).to_be_visible()
    await expect(page.locator("#password")).to_be_visible()
    await expect(page.locator("button[type='submit']")).to_be_visible()


@pytest.mark.smoke
@pytest.mark.asyncio
async def test_successful_login(page: Page) -> None:
    """Login with valid credentials redirects to secure area."""
    await page.goto("https://the-internet.herokuapp.com/login")
    await page.locator("#username").fill("tomsmith")
    await page.locator("#password").fill("SuperSecretPassword!")
    await page.locator("button[type='submit']").click()
    await page.wait_for_load_state("networkidle")
    assert "secure" in page.url
    await expect(page.locator(".flash.success")).to_be_visible()


@pytest.mark.negative
@pytest.mark.asyncio
async def test_login_with_wrong_password(page: Page) -> None:
    """Wrong password shows an error message on the same page."""
    await page.goto("https://the-internet.herokuapp.com/login")
    await page.locator("#username").fill("tomsmith")
    await page.locator("#password").fill("wrongpassword123")
    await page.locator("button[type='submit']").click()
    await expect(page.locator(".flash.error")).to_be_visible()
    assert "login" in page.url


@pytest.mark.negative
@pytest.mark.asyncio
async def test_login_with_empty_credentials(page: Page) -> None:
    """Submitting empty form shows an error."""
    await page.goto("https://the-internet.herokuapp.com/login")
    await page.locator("button[type='submit']").click()
    await expect(page.locator(".flash.error")).to_be_visible()


@pytest.mark.functional
@pytest.mark.asyncio
async def test_logout_after_successful_login(page: Page) -> None:
    """User can log out after a successful login."""
    await page.goto("https://the-internet.herokuapp.com/login")
    await page.locator("#username").fill("tomsmith")
    await page.locator("#password").fill("SuperSecretPassword!")
    await page.locator("button[type='submit']").click()
    await page.wait_for_load_state("networkidle")
    await page.locator("a[href='/logout']").click()
    await page.wait_for_load_state("networkidle")
    assert "login" in page.url
    await expect(page.locator(".flash.success")).to_be_visible()


@pytest.mark.functional
@pytest.mark.asyncio
async def test_login_page_title(page: Page) -> None:
    """Login page has the expected title."""
    await page.goto("https://the-internet.herokuapp.com/login")
    await expect(page).to_have_title("The Internet")
