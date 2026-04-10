#!/usr/bin/env python3
"""
Inspect iframe structure
"""

import asyncio
import sys, os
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

            # List all iframes
            iframes = page.locator("iframe")
            iframe_count = await iframes.count()
            print(f"Total iframes: {iframe_count}\n")

            for i in range(iframe_count):
                print(f"\nIFrame #{i}:")
                iframe = iframes.nth(i)

                # Get attributes
                id_attr = await iframe.get_attribute("id")
                name_attr = await iframe.get_attribute("name")
                src_attr = await iframe.get_attribute("src")
                class_attr = await iframe.get_attribute("class")

                print(f"  ID: {id_attr}")
                print(f"  Name: {name_attr}")
                print(f"  Src: {src_attr}")
                print(f"  Class: {class_attr}")

                # Try to get content
                try:
                    frame = page.frame_locator(f"iframe").nth(i)
                    body = frame.locator("body")
                    body_count = await body.count()
                    print(f"  Body found: {body_count > 0}")

                    if body_count > 0:
                        text = await body.inner_text()
                        print(f"  Content length: {len(text)} chars")
                        print(f"  First 100 chars: {text[:100].replace(chr(10), ' ')}")
                except Exception as e:
                    print(f"  Error accessing: {e}")

            # Also check if there's a main content area
            print("\n\nLooking for main content elements...")
            main = page.locator("main, [role='main']")
            main_count = await main.count()
            print(f"Main elements: {main_count}")

            # Check for specific keywords in page
            print("\nDirect element checks:")
            for selector in ["[id*='my'], [id*='task'], [class*='my'], [class*='task']"]:
                elems = page.locator(selector)
                count = await elems.count()
                print(f"  {selector}: {count} elements")

            await page.wait_for_timeout(10000)

        finally:
            try:
                await browser.close()
            except:
                pass


asyncio.run(main())
