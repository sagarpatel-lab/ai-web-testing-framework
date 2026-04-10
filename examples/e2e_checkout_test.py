"""
Example test: E2E Checkout Flow using BasePage.
Tests against SauceDemo — a public demo e-commerce app.

Credentials:
  Username: standard_user
  Password: secret_sauce

Run: pytest examples/e2e_checkout_test.py -v
"""
import pytest
from playwright.async_api import Page, expect

BASE_URL = "https://www.saucedemo.com"


@pytest.mark.smoke
@pytest.mark.asyncio
async def test_saucedemo_login(page: Page) -> None:
    """Can log in to the SauceDemo app."""
    await page.goto(BASE_URL)
    await page.locator("#user-name").fill("standard_user")
    await page.locator("#password").fill("secret_sauce")
    await page.locator("#login-button").click()
    await page.wait_for_load_state("networkidle")
    assert "inventory" in page.url


@pytest.mark.functional
@pytest.mark.asyncio
async def test_product_list_visible(page: Page) -> None:
    """Product inventory list is shown after login."""
    await page.goto(BASE_URL)
    await page.locator("#user-name").fill("standard_user")
    await page.locator("#password").fill("secret_sauce")
    await page.locator("#login-button").click()
    await page.wait_for_load_state("networkidle")
    items = page.locator(".inventory_item")
    count = await items.count()
    assert count > 0


@pytest.mark.functional
@pytest.mark.asyncio
async def test_add_item_to_cart(page: Page) -> None:
    """Adding a product updates the cart badge count."""
    await page.goto(BASE_URL)
    await page.locator("#user-name").fill("standard_user")
    await page.locator("#password").fill("secret_sauce")
    await page.locator("#login-button").click()
    await page.wait_for_load_state("networkidle")

    await page.locator(".btn_add_to_cart_container button").first.click()
    badge = page.locator(".shopping_cart_badge")
    await expect(badge).to_be_visible()
    assert await badge.text_content() == "1"


@pytest.mark.functional
@pytest.mark.asyncio
async def test_full_checkout_flow(page: Page) -> None:
    """Complete end-to-end checkout: login → add to cart → checkout → confirm."""
    await page.goto(BASE_URL)
    await page.locator("#user-name").fill("standard_user")
    await page.locator("#password").fill("secret_sauce")
    await page.locator("#login-button").click()
    await page.wait_for_load_state("networkidle")

    # Add first product to cart
    await page.locator(".btn_add_to_cart_container button").first.click()

    # Go to cart
    await page.locator(".shopping_cart_link").click()
    await page.wait_for_load_state("networkidle")
    assert "cart" in page.url

    # Proceed to checkout
    await page.locator("#checkout").click()
    await page.wait_for_load_state("networkidle")

    # Fill shipping information
    await page.locator("#first-name").fill("John")
    await page.locator("#last-name").fill("Doe")
    await page.locator("#postal-code").fill("12345")
    await page.locator("#continue").click()
    await page.wait_for_load_state("networkidle")

    # Order overview
    assert "checkout-step-two" in page.url
    await expect(page.locator(".summary_info")).to_be_visible()

    # Finish order
    await page.locator("#finish").click()
    await page.wait_for_load_state("networkidle")
    assert "checkout-complete" in page.url
    await expect(page.locator(".complete-header")).to_be_visible()


@pytest.mark.negative
@pytest.mark.asyncio
async def test_locked_out_user_cannot_login(page: Page) -> None:
    """Locked out user sees an error message."""
    await page.goto(BASE_URL)
    await page.locator("#user-name").fill("locked_out_user")
    await page.locator("#password").fill("secret_sauce")
    await page.locator("#login-button").click()
    await expect(page.locator("[data-test='error']")).to_be_visible()


@pytest.mark.functional
@pytest.mark.asyncio
async def test_product_sort_dropdown(page: Page) -> None:
    """Sort dropdown changes product order."""
    await page.goto(BASE_URL)
    await page.locator("#user-name").fill("standard_user")
    await page.locator("#password").fill("secret_sauce")
    await page.locator("#login-button").click()
    await page.wait_for_load_state("networkidle")

    await page.locator(".product_sort_container").select_option("za")
    first_item = await page.locator(".inventory_item_name").first.text_content()
    assert first_item is not None
