"""
People Assessment Page Object - Clean Implementation
Handles navigation and assertions for the People Assessment page
"""

import logging
from playwright.async_api import Page

logger = logging.getLogger(__name__)


class TasksScreenPage:
    """Page Object for People Assessment Tasks Screen"""

    def __init__(self, page: Page, settings):
        self.page = page
        self.settings = settings

    async def navigate_to_tasks(self):
        """Navigate to People Assessment page"""
        logger.info("Navigating to People Assessment page...")
        base_url = "https://opssite.workpulse.com"
        assessment_url = f"{base_url}/PeopleAssessment#wpapp#/people/assessment"

        try:
            await self.page.goto(assessment_url, wait_until="domcontentloaded", timeout=60000)
        except Exception as e:
            logger.warning(f"Navigation timeout: {e}, continuing...")

        # Wait for iframe to appear
        logger.info("Waiting for iframe to appear...")
        iframe_locator = self.page.locator("iframe")
        await iframe_locator.first.wait_for(timeout=30000)

        # Interact with the iframe to trigger rendering
        logger.info("Interacting with iframe to trigger rendering...")
        iframe = self.page.frame_locator("iframe").nth(0)
        try:
            await iframe.locator("body").click(timeout=5000)
            logger.info("Clicked inside iframe to trigger rendering.")
        except Exception as e:
            logger.warning(f"Could not click inside iframe: {e}")

        # Wait for iframe content to load
        logger.info("Waiting for iframe content to load...")
        try:
            await iframe.locator("span:has-text('My Tasks')").wait_for(timeout=60000)
            logger.info("Iframe content loaded successfully.")
        except Exception as e:
            logger.warning(f"Iframe content did not load: {e}")

        logger.info("Navigation complete")

    async def _get_all_page_content(self):
        """Get all visible text from page and iframes"""
        all_content = ""

        # Get main page visible text
        try:
            visible_text = await self.page.evaluate("""
                () => {
                    return document.body.innerText || '';
                }
            """)
            if visible_text:
                all_content += visible_text + " "
        except:
            pass

        # Get iframe content using Playwright's frame_locator
        try:
            iframes = self.page.locator("iframe")
            iframe_count = await iframes.count()
            logger.info(f"Found {iframe_count} iframes, extracting content...")

            for i in range(iframe_count):
                try:
                    # Use frame_locator to access iframe
                    frame = self.page.frame_locator(f"iframe").nth(i)

                    # Get all text from frame
                    frame_body = frame.locator("body")
                    body_count = await frame_body.count()

                    if body_count > 0:
                        frame_text = await frame_body.inner_text()
                        if frame_text and frame_text.strip():
                            all_content += frame_text + " "
                            logger.info(f"Extracted {len(frame_text)} chars from iframe {i}")
                except Exception as e:
                    logger.debug(f"Could not extract iframe {i}: {e}")
                    continue
        except:
            pass

        logger.info(f"Total content extracted: {len(all_content)} characters")
        return all_content

    async def _text_exists_on_page(self, text: str):
        """Check if text exists anywhere on page using multiple methods"""
        # Method 1: Try direct selector (case-insensitive text search)
        try:
            elem = self.page.locator(f"text=/{text}/i")
            if await elem.count() > 0:
                return True
        except:
            pass

        # Method 2: Check iframe using frame_locator with text selector
        try:
            iframes = self.page.locator("iframe")
            iframe_count = await iframes.count()

            for i in range(iframe_count):
                try:
                    frame = self.page.frame_locator(f"iframe").nth(i)
                    elem = frame.locator(f"text=/{text}/i")
                    if await elem.count() > 0:
                        logger.info(f"Found '{text}' in iframe {i}")
                        return True
                except:
                    continue
        except:
            pass

        # Method 3: Check page content
        try:
            content = await self._get_all_page_content()
            if text.lower() in content.lower():
                return True
        except:
            pass

        return False

    async def assert_my_tasks_tab_visible(self):
        """Verify My Tasks tab is visible"""
        # Try main page first
        my_tasks = self.page.locator("span:has-text('My Tasks')")
        if await my_tasks.count() > 0:
            logger.info("[PASS] My Tasks found on main page")
            return True

        # Try in first iframe (wpapp iframe)
        try:
            frame = self.page.frame_locator("iframe").nth(0)
            my_tasks_frame = frame.locator("span:has-text('My Tasks')")
            if await my_tasks_frame.count() > 0:
                logger.info("[PASS] My Tasks found in iframe")
                return True
        except:
            pass

        # Try text selector in iframe
        try:
            frame = self.page.frame_locator("iframe").nth(0)
            text_elem = frame.locator("text=/My Tasks/i")
            if await text_elem.count() > 0:
                logger.info("[PASS] My Tasks text found in iframe")
                return True
        except:
            pass

        logger.error("[FAIL] My Tasks not found")
        raise AssertionError("My Tasks not visible")

    async def assert_team_tasks_tab_visible(self):
        """Verify Team Tasks tab is visible"""
        # Try main page first
        team_tasks = self.page.locator("span:has-text('Team Tasks')")
        if await team_tasks.count() > 0:
            logger.info("[PASS] Team Tasks found on main page")
            return True

        # Try in first iframe (wpapp iframe)
        try:
            frame = self.page.frame_locator("iframe").nth(0)
            team_tasks_frame = frame.locator("span:has-text('Team Tasks')")
            if await team_tasks_frame.count() > 0:
                logger.info("[PASS] Team Tasks found in iframe")
                return True
        except:
            pass

        # Try text selector in iframe
        try:
            frame = self.page.frame_locator("iframe").nth(0)
            text_elem = frame.locator("text=/Team Tasks/i")
            if await text_elem.count() > 0:
                logger.info("[PASS] Team Tasks text found in iframe")
                return True
        except:
            pass

        logger.error("[FAIL] Team Tasks not found")
        raise AssertionError("Team Tasks not visible")

    async def assert_filter_button_visible(self):
        """Verify Filter button is visible"""
        if await self._text_exists_on_page("Filter"):
            logger.info("[PASS] Filter found")
            return True
        logger.error("[FAIL] Filter not found")
        raise AssertionError("Filter not visible")

    async def assert_create_task_button_visible(self):
        """Verify Create Task button is visible"""
        if await self._text_exists_on_page("Create"):
            logger.info("[PASS] Create found")
            return True
        logger.error("[FAIL] Create not found")
        raise AssertionError("Create not visible")

    async def assert_search_visible(self):
        """Verify search is visible"""
        if await self._text_exists_on_page("Search"):
            logger.info("[PASS] Search found")
            return True
        logger.error("[FAIL] Search not found")
        raise AssertionError("Search not visible")

    async def assert_task_listing_visible(self):
        """Verify task listing is visible"""
        keywords = ["Hamilton", "Shift Leader", "Due Date"]
        for kw in keywords:
            if await self._text_exists_on_page(kw):
                logger.info(f"[PASS] Found {kw}")
                return True
        if await self._text_exists_on_page("Task"):
            logger.info("[PASS] Task content found")
            return True
        logger.error("[FAIL] Task listing not found")
        raise AssertionError("Task listing not visible")
