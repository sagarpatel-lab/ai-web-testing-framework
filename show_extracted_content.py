#!/usr/bin/env python3
"""
Diagnostic - Show exactly what content we're extracting
"""

import asyncio
import sys
import os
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

            # Get content
            content = await tasks_page._get_all_page_content()

            print("\n" + "="*100)
            print("EXTRACTED PAGE CONTENT")
            print("="*100 + "\n")

            # Show snippet
            print(f"Total length: {len(content)} characters\n")
            print("First 2000 characters of content:")
            print("-" * 100)
            print(content[:2000])
            print("-" * 100 + "\n")

            # Search for keywords
            print("KEYWORD SEARCH:")
            keywords = [
                "My Tasks",
                "my tasks",
                "My Task",
                "Tasks",
                "Team Tasks",
                "team tasks",
                "Search",
                "search",
                "Filter",
                "Create",
                "Hamilton",
                "Shift Leader"
            ]

            for kw in keywords:
                found = kw in content or kw.lower() in content.lower()
                count = content.lower().count(kw.lower())
                symbol = "[YES]" if found else "[NO ]"
                print(f"  {symbol} '{kw}' - {count} occurrences")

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
