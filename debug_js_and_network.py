#!/usr/bin/env python3
"""
Debug JavaScript execution and network requests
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

        # Capture console logs
        page.on("console", lambda msg: print(f"[CONSOLE] {msg.type}: {msg.text}"))

        # Capture network requests
        page.on("request", lambda req: print(f"[REQUEST] {req.method} {req.url}"))
        page.on("response", lambda res: print(f"[RESPONSE] {res.status} {res.url}"))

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

            # Step 3: Wait for iframe and log activity
            print("\nWaiting for iframe content...")
            iframe = page.frame_locator("iframe").nth(0)
            try:
                await iframe.locator("body").wait_for(timeout=30000)
                print("Iframe body loaded.")
            except Exception as e:
                print(f"Iframe body did not load: {e}")

            # Step 4: Log visible text
            print("\nVisible text on page:")
            visible_text = await page.locator("body").inner_text()
            print(visible_text[:1000])

            await page.wait_for_timeout(10000)

        finally:
            try:
                await browser.close()
            except:
                pass

asyncio.run(main())
