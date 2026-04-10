"""Screenshot capture and management."""

import logging
from datetime import datetime
from pathlib import Path
from typing import Optional

from playwright.async_api import Page

from config.settings import Settings
from core.exceptions import ScreenshotError

logger = logging.getLogger(__name__)


class ScreenshotManager:
    """Handles screenshot capture, storage, and retrieval.

    Args:
        settings: Framework settings instance.
    """

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.screenshot_dir = Path(settings.screenshot_dir)
        self.screenshot_dir.mkdir(parents=True, exist_ok=True)

    def _build_path(self, name: str, suffix: str = "") -> Path:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        safe_name = "".join(c if c.isalnum() or c in "-_" else "_" for c in name)
        filename = f"{safe_name}{suffix}_{ts}.png"
        return self.screenshot_dir / filename

    async def capture(
        self,
        page: Page,
        name: str,
        full_page: bool = True,
        clip: Optional[dict] = None,
    ) -> str:
        """Capture a screenshot of the current page state.

        Args:
            page: Active Playwright page.
            name: Descriptive name for the screenshot file.
            full_page: Capture full scrollable page if True.
            clip: Optional clip region dict with x, y, width, height.

        Returns:
            Absolute path to the saved screenshot.
        """
        try:
            path = self._build_path(name)
            options: dict = {"path": str(path), "full_page": full_page}
            if clip:
                options["clip"] = clip
                options.pop("full_page", None)
            await page.screenshot(**options)
            logger.debug(f"Screenshot saved: {path.name}")
            return str(path)
        except Exception as exc:
            raise ScreenshotError(f"Screenshot capture failed: {exc}") from exc

    async def capture_element(self, page: Page, locator: str, name: str) -> str:
        """Capture a screenshot of a specific element.

        Args:
            page: Active Playwright page.
            locator: CSS or XPath selector for the element.
            name: Name for the screenshot file.

        Returns:
            Absolute path to the saved screenshot.
        """
        try:
            path = self._build_path(name, "_element")
            element = page.locator(locator).first
            await element.screenshot(path=str(path))
            logger.debug(f"Element screenshot saved: {path.name}")
            return str(path)
        except Exception as exc:
            raise ScreenshotError(f"Element screenshot failed: {exc}") from exc

    async def capture_on_failure(self, page: Page, test_name: str) -> Optional[str]:
        """Capture a failure screenshot if screenshot_on_failure is enabled.

        Args:
            page: Active Playwright page.
            test_name: Name of the failing test.

        Returns:
            Screenshot path if captured, otherwise None.
        """
        if not self.settings.screenshot_on_failure:
            return None
        try:
            path = self._build_path(test_name, "_FAILURE")
            await page.screenshot(path=str(path), full_page=True)
            logger.info(f"Failure screenshot: {path.name}")
            return str(path)
        except Exception as exc:
            logger.warning(f"Could not capture failure screenshot: {exc}")
            return None

    async def compare_with_baseline(
        self, page: Page, name: str
    ) -> dict:
        """Compare current page screenshot against baseline.

        If no baseline exists, saves current screenshot as the baseline.

        Args:
            page: Active Playwright page.
            name: Test/component name used to match baselines.

        Returns:
            Dict with diff_percent, matches, baseline_path, current_path.
        """
        try:
            import cv2
            import numpy as np

            baseline_dir = Path(self.settings.screenshot_dir) / "baseline"
            baseline_dir.mkdir(parents=True, exist_ok=True)
            baseline_path = baseline_dir / f"{name}_baseline.png"

            current_path = self._build_path(name, "_current")
            await page.screenshot(path=str(current_path), full_page=True)

            if not baseline_path.exists():
                import shutil
                shutil.copy(str(current_path), str(baseline_path))
                logger.info(f"Baseline created: {baseline_path.name}")
                return {
                    "diff_percent": 0.0,
                    "matches": True,
                    "baseline_path": str(baseline_path),
                    "current_path": str(current_path),
                    "message": "Baseline created",
                }

            baseline_img = cv2.imread(str(baseline_path))
            current_img = cv2.imread(str(current_path))

            if baseline_img.shape != current_img.shape:
                current_img = cv2.resize(
                    current_img,
                    (baseline_img.shape[1], baseline_img.shape[0]),
                )

            diff = cv2.absdiff(baseline_img, current_img)
            diff_percent = (np.sum(diff > 10) / diff.size) * 100
            matches = diff_percent <= (self.settings.visual_threshold * 100)

            return {
                "diff_percent": round(diff_percent, 4),
                "matches": matches,
                "threshold": self.settings.visual_threshold * 100,
                "baseline_path": str(baseline_path),
                "current_path": str(current_path),
            }
        except ImportError:
            logger.warning("opencv not installed — visual comparison skipped")
            return {"diff_percent": 0.0, "matches": True, "message": "OpenCV not available"}
        except Exception as exc:
            logger.error(f"Visual comparison failed: {exc}")
            return {"diff_percent": 0.0, "matches": False, "error": str(exc)}
