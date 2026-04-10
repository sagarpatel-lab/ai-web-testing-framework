"""
Example test: Google Search
Demonstrates using BasePage with the framework directly.

Run: pytest examples/google_search_test.py -v
"""
import pytest
from playwright.async_api import Page, expect


@pytest.mark.smoke
@pytest.mark.asyncio
async def test_google_loads(page: Page) -> None:
    """Google homepage loads with the search box visible."""
    await page.goto("https://www.google.com")
    await expect(page.locator("input[name='q']")).to_be_visible()


@pytest.mark.smoke
@pytest.mark.asyncio
async def test_google_search_returns_results(page: Page) -> None:
    """A search query returns results on the results page."""
    await page.goto("https://www.google.com")
    await page.locator("input[name='q']").fill("Playwright automation testing")
    await page.keyboard.press("Enter")
    await page.wait_for_load_state("networkidle")
    assert "search" in page.url
    await expect(page.locator("#search")).to_be_visible()


@pytest.mark.functional
@pytest.mark.asyncio
async def test_google_title(page: Page) -> None:
    """Page title contains 'Google'."""
    await page.goto("https://www.google.com")
    await expect(page).to_have_title("Google")


@pytest.mark.functional
@pytest.mark.asyncio
async def test_google_search_input_accepts_text(page: Page) -> None:
    """Search box accepts typed input."""
    await page.goto("https://www.google.com")
    input_el = page.locator("input[name='q']")
    await input_el.fill("hello world")
    assert await input_el.input_value() == "hello world"
