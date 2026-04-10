#!/usr/bin/env python3
"""
Clear cache and perform a hard refresh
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
        context = await browser.new_context()
        page = await context.new_page()

        try:
            # Step 1: Clear cache
            print("\nClearing browser cache...")
            await context.clear_cookies()
            await context.clear_permissions()
            print("Cache cleared.")

            # Step 2: Login
            login_page = WorkpulseLoginPage(page, settings)
            await login_page.open(url=creds["url"])
            await login_page.login(creds["username"], creds["password"], creds.get("accessid", ""))
            await login_page.assert_login_success()

            # Step 3: Navigate to People Assessment
            print("\nNavigating to People Assessment page...")
            assessment_url = "https://opssite.workpulse.com/PeopleAssessment#wpapp#/people/assessment"
            await page.goto(assessment_url, wait_until="domcontentloaded", timeout=60000)

            # Step 4: Perform a hard refresh
            print("\nPerforming a hard refresh...")
            await page.reload(wait_until="domcontentloaded")
            print("Hard refresh completed.")

            # Step 5: Inspect visible content
            print("\nInspecting visible content...")
            visible_text = await page.locator("body").inner_text()
            print("Visible content:")
            print(visible_text[:1000])  # Print first 1000 characters

            await page.wait_for_timeout(10000)

        finally:
            try:
                await browser.close()
            except:
                pass

asyncio.run(main())
