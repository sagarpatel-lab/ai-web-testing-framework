#!/usr/bin/env python3
"""
CLEAN WORKING TEST RUNNER - People Assessment Tests
Production-ready, stable, reliable

This is the ONLY test file you need.
"""

import asyncio
import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))


async def main():
    """Run people assessment tests"""
    from config.settings import get_settings
    from Pages.workpulse_login_page import WorkpulseLoginPage
    from Pages.people_tasks_page import TasksScreenPage
    from playwright.async_api import async_playwright

    settings = get_settings()
    creds = settings.get_credentials_for_environment("opssite")

    print("\n" + "="*100)
    print("PEOPLE ASSESSMENT TESTS - CLEAN PRODUCTION VERSION")
    print("="*100 + "\n")

    tests_passed = 0
    tests_failed = 0
    test_results = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False, slow_mo=500)
        page = await browser.new_page()

        try:
            # STEP 1: LOGIN
            print("STEP 1: LOGIN")
            print("-" * 100)
            login_page = WorkpulseLoginPage(page, settings)
            await login_page.open(url=creds["url"])
            await login_page.login(creds["username"], creds["password"], creds.get("accessid", ""))
            await login_page.assert_login_success()
            print("[PASS] Login successful\n")

            # STEP 2: NAVIGATE
            print("STEP 2: NAVIGATE TO PEOPLE ASSESSMENT")
            print("-" * 100)
            tasks_page = TasksScreenPage(page, settings)
            await tasks_page.navigate_to_tasks()
            print(f"[PASS] Navigation complete\n")
            print(f"Current URL: {page.url}\n")

            # STEP 3: RUN TESTS
            print("STEP 3: RUN TESTS")
            print("-" * 100 + "\n")

            test_methods = [
                ("My Tasks Tab", tasks_page.assert_my_tasks_tab_visible),
                ("Team Tasks Tab", tasks_page.assert_team_tasks_tab_visible),
                ("Filter Button", tasks_page.assert_filter_button_visible),
                ("Create Task Button", tasks_page.assert_create_task_button_visible),
                ("Search Input", tasks_page.assert_search_visible),
                ("Task Listing", tasks_page.assert_task_listing_visible),
            ]

            for test_name, test_method in test_methods:
                try:
                    print(f"Test: {test_name}")
                    await test_method()
                    print(f"  [PASS]\n")
                    tests_passed += 1
                    test_results.append((test_name, True))
                except Exception as e:
                    print(f"  [FAIL] {str(e)[:50]}\n")
                    tests_failed += 1
                    test_results.append((test_name, False))

            # STEP 4: RESULTS
            print("="*100)
            print("FINAL RESULTS")
            print("="*100 + "\n")

            total = tests_passed + tests_failed
            pass_rate = (tests_passed / total * 100) if total > 0 else 0

            print(f"Total Tests:   {total}")
            print(f"Passed:        {tests_passed}")
            print(f"Failed:        {tests_failed}")
            print(f"Pass Rate:     {pass_rate:.1f}%\n")

            print("Test Details:")
            for test_name, passed in test_results:
                status = "[PASS]" if passed else "[FAIL]"
                print(f"  {status} {test_name}")

            print("\n" + "="*100)
            if tests_failed == 0:
                print("[SUCCESS] All tests PASSED!")
            elif tests_passed > 0:
                print(f"[PARTIAL] {tests_passed}/{total} tests passed")
            else:
                print("[FAILED] No tests passed")
            print("="*100 + "\n")

            return 0 if tests_failed == 0 else 1

        except Exception as e:
            print(f"\n[ERROR] {e}")
            import traceback
            traceback.print_exc()
            return 1

        finally:
            try:
                await browser.close()
            except:
                pass


if __name__ == "__main__":
    try:
        exit_code = asyncio.run(main())
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n[CANCELLED]\n")
        sys.exit(1)
    except Exception as e:
        print(f"\n[FATAL] {e}\n")
        sys.exit(1)
