#!/usr/bin/env python3
"""Check iframe src and try direct navigation"""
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
            print("IFRAME ANALYSIS")
            print("="*100 + "\n")

            # Get iframe src
            iframe = page.locator("iframe").nth(0)
            src = await iframe.get_attribute("src")
            print(f"IFrame src: {src}\n")

            # Try to navigate directly to iframe content
            if src:
                # Build full URL
                current_url = page.url
                base = current_url.split("/PeopleAssessment")[0]

                if src.startswith("http"):
                    full_url = src
                elif src.startswith(".."):
                    full_url = base + "/" + src
                else:
                    full_url = base + "/" + src

                print(f"Full iframe URL would be: {full_url}\n")

                # Try navigating to parent's navigation
                print("Current page URL:", page.url)
                print("\nTrying different navigation approaches...\n")

                # Check if page shows the content
                body_text = await page.locator("body").inner_text()
                print(f"Body text length: {len(body_text)}")
                print(f"Body contains 'My Tasks': {'My Tasks' in body_text}")
                print(f"Body contains 'Hamilton': {'Hamilton' in body_text}")

                # Check if maybe we need to look at the visible page differently
                print("\n\nVisible text snippets:")
                text_lines = body_text.split("\n")[:30]
                for i, line in enumerate(text_lines, 1):
                    if line.strip():
                        print(f"  {i}. {line.strip()[:80]}")

            await page.wait_for_timeout(10000)

        finally:
            try:
                await browser.close()
            except:
                pass

asyncio.run(main())
