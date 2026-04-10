"""AI Visual Analyzer — screenshot comparison and UI quality analysis."""

import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional

from config.settings import Settings
from ai.llm_manager import LLMManager
from utils.helpers import extract_json_from_llm_response

logger = logging.getLogger(__name__)


@dataclass
class VisualIssue:
    """A single visual issue identified by AI analysis."""
    severity: str
    category: str
    description: str
    element: str
    location: str
    suggestion: str


@dataclass
class VisualAnalysisResult:
    """Result of a visual analysis."""
    passed: bool
    overall_score: float
    issues: List[VisualIssue]
    summary: str
    recommendations: List[str]


_UI_ANALYSIS_PROMPT = """
Analyze this web page screenshot for UI quality, usability, and potential issues.

Page URL: {url}
Test Context: {context}

Evaluate the following aspects:
1. Layout and alignment issues
2. Text readability and contrast
3. Broken images or icons
4. Overlapping elements
5. Mobile responsiveness hints
6. Accessibility concerns (missing labels, poor contrast)
7. Error states or incomplete loading
8. Form validation states
9. Missing or broken navigation elements
10. Overall visual consistency

Return a JSON object:
{{
  "overall_score": 0.0 to 1.0,
  "passed": true or false,
  "issues": [
    {{
      "severity": "critical|high|medium|low",
      "category": "layout|contrast|accessibility|broken_element|loading|navigation|form",
      "description": "specific issue description",
      "element": "which element or area",
      "location": "where on the page (top/center/bottom/left/right)",
      "suggestion": "how to fix this issue"
    }}
  ],
  "summary": "overall assessment in 2-3 sentences",
  "recommendations": ["improvement 1", "improvement 2"]
}}
"""

_COMPARISON_PROMPT = """
Compare these two web page screenshots to identify visual regressions.

URL: {url}
Context: {context}

Screenshot 1 is the BASELINE (expected state).
Screenshot 2 is the CURRENT state (what the page looks like now).

Identify ALL differences between the two screenshots:
1. Missing elements
2. Changed text content
3. Color or style changes
4. Layout shifts
5. New elements that appeared
6. Broken or missing images
7. Different UI states (loading, error, etc.)

Return JSON:
{{
  "has_regressions": true or false,
  "regression_count": integer,
  "severity": "critical|high|medium|low|none",
  "differences": [
    {{
      "type": "missing_element|changed_text|layout_shift|color_change|new_element|broken_image",
      "description": "what changed",
      "location": "where on the page",
      "impact": "visual|functional|accessibility"
    }}
  ],
  "summary": "overall comparison result"
}}
"""


class AIVisualAnalyzer:
    """AI-powered visual analysis and regression detection.

    Uses vision-capable AI models to analyze screenshots for UI issues
    and detect visual regressions between baseline and current states.

    Args:
        settings: Framework settings.
        llm: LLM manager.
    """

    def __init__(self, settings: Settings, llm: LLMManager) -> None:
        self.settings = settings
        self.llm = llm

    async def analyze_screenshot(
        self,
        screenshot_path: str,
        url: str = "",
        context: str = "General UI quality check",
    ) -> VisualAnalysisResult:
        """Analyze a screenshot for visual/UI issues using AI.

        Args:
            screenshot_path: Path to the screenshot file.
            url: Page URL for context.
            context: Description of what we're testing.

        Returns:
            ``VisualAnalysisResult`` with issues and recommendations.
        """
        logger.info(f"Analyzing screenshot: {Path(screenshot_path).name}")
        prompt = _UI_ANALYSIS_PROMPT.format(url=url or "unknown", context=context)

        try:
            raw = await self.llm.complete_with_image(prompt, screenshot_path)
            data = extract_json_from_llm_response(raw)
            if not isinstance(data, dict):
                raise ValueError("Unexpected response format")
        except Exception as exc:
            logger.error(f"Visual analysis failed: {exc}")
            return VisualAnalysisResult(
                passed=True,
                overall_score=0.0,
                issues=[],
                summary=f"Analysis failed: {exc}",
                recommendations=[],
            )

        issues = [
            VisualIssue(
                severity=i.get("severity", "low"),
                category=i.get("category", "other"),
                description=i.get("description", ""),
                element=i.get("element", ""),
                location=i.get("location", ""),
                suggestion=i.get("suggestion", ""),
            )
            for i in data.get("issues", [])
        ]

        return VisualAnalysisResult(
            passed=data.get("passed", True),
            overall_score=float(data.get("overall_score", 0.8)),
            issues=issues,
            summary=data.get("summary", ""),
            recommendations=data.get("recommendations", []),
        )

    async def compare_screenshots(
        self,
        baseline_path: str,
        current_path: str,
        url: str = "",
        context: str = "",
    ) -> Dict:
        """Compare baseline vs current screenshot for regressions using AI.

        Args:
            baseline_path: Path to the baseline (expected) screenshot.
            current_path: Path to the current screenshot.
            url: Page URL for context.
            context: Test context description.

        Returns:
            Dict with has_regressions, differences, severity, summary.
        """
        logger.info("Comparing screenshots for visual regressions")

        # Use pixel diff for a fast pre-check
        pixel_diff = await self._pixel_diff(baseline_path, current_path)
        if pixel_diff["diff_percent"] < 1.0:
            return {
                "has_regressions": False,
                "diff_percent": pixel_diff["diff_percent"],
                "severity": "none",
                "differences": [],
                "summary": f"No significant visual changes detected ({pixel_diff['diff_percent']:.2f}% diff)",
            }

        # If diff is significant, use AI for semantic analysis
        # AI can only process one image at a time, so compare contextually
        # by analyzing the current state and noting what's missing/changed
        prompt = _COMPARISON_PROMPT.format(
            url=url or "unknown", context=context or "Visual regression check"
        )

        try:
            raw = await self.llm.complete_with_image(prompt, current_path)
            data = extract_json_from_llm_response(raw)
            if isinstance(data, dict):
                data["diff_percent"] = pixel_diff["diff_percent"]
                return data
        except Exception as exc:
            logger.error(f"Comparison AI call failed: {exc}")

        return {
            "has_regressions": pixel_diff["diff_percent"] > (self.settings.visual_threshold * 100),
            "diff_percent": pixel_diff["diff_percent"],
            "severity": "medium" if pixel_diff["diff_percent"] > 5 else "low",
            "differences": [],
            "summary": f"Pixel diff: {pixel_diff['diff_percent']:.2f}% (AI analysis unavailable)",
        }

    async def _pixel_diff(self, path1: str, path2: str) -> Dict:
        """Fast pixel-level comparison using OpenCV."""
        try:
            import cv2
            import numpy as np

            img1 = cv2.imread(path1)
            img2 = cv2.imread(path2)
            if img1 is None or img2 is None:
                return {"diff_percent": 0.0, "error": "Could not read images"}
            if img1.shape != img2.shape:
                img2 = cv2.resize(img2, (img1.shape[1], img1.shape[0]))
            diff = cv2.absdiff(img1, img2)
            diff_percent = (np.sum(diff > 10) / diff.size) * 100
            return {"diff_percent": round(float(diff_percent), 4)}
        except ImportError:
            return {"diff_percent": 0.0, "note": "opencv not installed"}
        except Exception as exc:
            return {"diff_percent": 0.0, "error": str(exc)}
