#!/usr/bin/env python3
"""
Wait for dynamically loaded content and inspect iframe DOM
"""
import asyncio, sys, os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

async def main():
    from config.settings import get_settings
    from Pages.workpulse_login_page import WorkpulseLoginPage
    from playwright.async_api import async_playwright

    settings = get_settings()
    creds = settings.get_credentials_for_environment("opssite")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False, slow_mo=500)
        page = await browser.new_page()

        try:
            # Step 1: Login
            login_page = WorkpulseLoginPage(page, settings)
            await login_page.open(url=creds["url"])
            await login_page.login(creds["username"], creds["password"], creds.get("accessid", ""))
            await login_page.assert_login_success()

            # Step 2: Navigate to People Assessment
            print("\nNavigating to People Assessment page...")
            assessment_url = "https://opssite.workpulse.com/PeopleAssessment#wpapp#/people/assessment"
            await page.goto(assessment_url, wait_until="domcontentloaded", timeout=60000)

            # Step 3: Access iframe
            print("\nAccessing iframe...")
            iframe_element = await page.locator("iframe").first.element_handle()
            iframe = await iframe_element.content_frame()

            # Step 4: Wait for dynamically loaded content
            print("\nWaiting for dynamically loaded content...")
            try:
                await iframe.wait_for_selector("#mobile-events-area div", timeout=60000)
                print("Dynamically loaded content is now available.")
            except Exception as e:
                print(f"Dynamically loaded content did not appear: {e}")

            # Step 5: Inspect dynamically loaded content
            print("\nInspecting dynamically loaded content...")
            try:
                dynamic_content = await iframe.evaluate("() => document.getElementById('mobile-events-area').innerHTML")
                print("Dynamically loaded content:")
                print(dynamic_content[:2000])  # Print first 2000 characters
            except Exception as e:
                print(f"Could not inspect dynamically loaded content: {e}")

            await page.wait_for_timeout(10000)

        finally:
            try:
                await browser.close()
            except:
                pass

asyncio.run(main())
