#!/usr/bin/env python3
"""Test span selectors"""
import asyncio, sys, os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

async def main():
    from config.settings import get_settings
    from Pages.workpulse_login_page import WorkpulseLoginPage
    from Pages.people_tasks_page import TasksScreenPage
    from playwright.async_api import async_playwright

    settings = get_settings()
    creds = settings.get_credentials_for_environment("opssite")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False, slow_mo=500)
        page = await browser.new_page()

        try:
            login_page = WorkpulseLoginPage(page, settings)
            await login_page.open(url=creds["url"])
            await login_page.login(creds["username"], creds["password"], creds.get("accessid", ""))
            await login_page.assert_login_success()

            tasks_page = TasksScreenPage(page, settings)
            await tasks_page.navigate_to_tasks()

            print("\n" + "="*100)
            print("SPAN SELECTOR TEST")
            print("="*100 + "\n")

            # Test selectors
            selectors = [
                "span:has-text('My Tasks')",
                "span:has-text('Team Tasks')",
                "span:has-text('Search')",
                "button:has-text('Create')",
                "span",
                "[class*='task']",
            ]

            print("Main Page:")
            for selector in selectors:
                try:
                    elem = page.locator(selector)
                    count = await elem.count()
                    print(f"  {selector}: {count}")
                except Exception as e:
                    print(f"  {selector}: ERROR - {e}")

            # Test iframe 0
            print("\n\nIFrame #0 (wpapp):")
            try:
                frame = page.frame_locator("iframe").nth(0)
                for selector in selectors:
                    try:
                        elem = frame.locator(selector)
                        count = await elem.count()
                        print(f"  {selector}: {count}")
                    except Exception as e:
                        print(f"  {selector}: ERROR")
            except Exception as e:
                print(f"  Cannot access iframe: {e}")

            print("\n" + "="*100)
            print("Browser will close in 10 seconds")
            print("="*100 + "\n")

            await page.wait_for_timeout(10000)

        finally:
            try:
                await browser.close()
            except:
                pass

asyncio.run(main())
