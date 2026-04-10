"""AI bug analyzer — deep analysis of test failures with actionable fixes."""

import logging
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional

from config.settings import Settings
from ai.llm_manager import LLMManager
from utils.helpers import extract_json_from_llm_response, generate_id

logger = logging.getLogger(__name__)


@dataclass
class BugReport:
    """Structured bug report produced from a test failure."""
    id: str
    test_name: str
    severity: str
    category: str
    title: str
    description: str
    root_cause: str
    steps_to_reproduce: List[str]
    expected_behaviour: str
    actual_behaviour: str
    fix_suggestions: List[str]
    affected_locator: Optional[str]
    screenshot_path: Optional[str]
    page_url: str
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    tags: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "test_name": self.test_name,
            "severity": self.severity,
            "category": self.category,
            "title": self.title,
            "description": self.description,
            "root_cause": self.root_cause,
            "steps_to_reproduce": self.steps_to_reproduce,
            "expected_behaviour": self.expected_behaviour,
            "actual_behaviour": self.actual_behaviour,
            "fix_suggestions": self.fix_suggestions,
            "affected_locator": self.affected_locator,
            "screenshot_path": self.screenshot_path,
            "page_url": self.page_url,
            "created_at": self.created_at,
            "tags": self.tags,
        }

    def to_jira_description(self) -> str:
        """Format bug report as Jira-compatible description."""
        lines = [
            f"h2. {self.title}",
            "",
            f"*Severity:* {self.severity.upper()}",
            f"*Category:* {self.category}",
            f"*Detected:* {self.created_at}",
            "",
            "h3. Description",
            self.description,
            "",
            "h3. Root Cause",
            self.root_cause,
            "",
            "h3. Steps to Reproduce",
        ]
        for i, step in enumerate(self.steps_to_reproduce, 1):
            lines.append(f"{i}. {step}")
        lines += [
            "",
            "h3. Expected vs Actual",
            f"*Expected:* {self.expected_behaviour}",
            f"*Actual:* {self.actual_behaviour}",
            "",
            "h3. Fix Suggestions",
        ]
        for fix in self.fix_suggestions:
            lines.append(f"* {fix}")
        if self.screenshot_path:
            lines += ["", f"*Screenshot:* {self.screenshot_path}"]
        return "\n".join(lines)

    def to_github_issue(self) -> str:
        """Format bug report as GitHub issue markdown."""
        lines = [
            f"## Bug: {self.title}",
            "",
            f"**Severity:** `{self.severity}`  ",
            f"**Category:** `{self.category}`  ",
            f"**URL:** {self.page_url}  ",
            f"**Detected:** {self.created_at}",
            "",
            "### Description",
            self.description,
            "",
            "### Root Cause",
            self.root_cause,
            "",
            "### Steps to Reproduce",
        ]
        for i, step in enumerate(self.steps_to_reproduce, 1):
            lines.append(f"{i}. {step}")
        lines += [
            "",
            "### Expected vs Actual",
            f"- **Expected:** {self.expected_behaviour}",
            f"- **Actual:** {self.actual_behaviour}",
            "",
            "### Fix Suggestions",
        ]
        for fix in self.fix_suggestions:
            lines.append(f"- {fix}")
        if self.tags:
            lines += ["", f"**Labels:** {', '.join(self.tags)}"]
        return "\n".join(lines)


_ANALYSIS_PROMPT = """
A web UI automated test has failed. Analyze the failure and produce a detailed bug report.

Test Name: {test_name}
Failed Step: {failed_step}
Error Message: {error_message}
Page URL: {page_url}
Locator Used: {locator}
Screenshot Available: {has_screenshot}

Page Context at Failure:
{page_context}

Return a JSON object with this exact structure:
{{
  "severity": "critical|high|medium|low",
  "category": "element_not_found|assertion_failed|navigation_error|timeout|javascript_error|visual_regression|authentication|network|other",
  "title": "short bug title (under 80 chars)",
  "description": "clear description of what failed and why it matters",
  "root_cause": "specific technical root cause",
  "steps_to_reproduce": ["step 1", "step 2", "step 3"],
  "expected_behaviour": "what should have happened",
  "actual_behaviour": "what actually happened",
  "fix_suggestions": ["concrete fix 1", "concrete fix 2", "concrete fix 3"],
  "tags": ["ui", "regression", "locator", etc]
}}

Severity guidelines:
- critical: Blocks core user flow (login, checkout, signup)
- high: Major feature broken, workaround exists
- medium: Non-critical feature affected
- low: Minor UI issue or cosmetic problem
"""


class AIBugAnalyzer:
    """Produces rich, actionable bug reports from test failures using AI.

    Args:
        settings: Framework settings.
        llm: LLM manager.
    """

    def __init__(self, settings: Settings, llm: LLMManager) -> None:
        self.settings = settings
        self.llm = llm

    async def analyze(
        self,
        test_name: str,
        failed_step: str,
        error_message: str,
        page_url: str,
        locator: str = "",
        page_context: str = "",
        screenshot_path: Optional[str] = None,
    ) -> BugReport:
        """Analyze a test failure and produce a detailed bug report.

        Args:
            test_name: Name of the failing test.
            failed_step: Description of the step that failed.
            error_message: Raw exception/error message.
            page_url: URL where the failure occurred.
            locator: Element locator involved (if applicable).
            page_context: DOM context at time of failure.
            screenshot_path: Path to failure screenshot.

        Returns:
            A populated ``BugReport`` instance.
        """
        logger.info(f"Analyzing failure: {test_name!r} — {failed_step!r}")

        prompt = _ANALYSIS_PROMPT.format(
            test_name=test_name,
            failed_step=failed_step,
            error_message=error_message[:1000],
            page_url=page_url,
            locator=locator or "N/A",
            has_screenshot="Yes" if screenshot_path else "No",
            page_context=page_context[:2000] or "Not available",
        )

        try:
            raw = await self.llm.complete(prompt)
            data = extract_json_from_llm_response(raw)
        except Exception as exc:
            logger.error(f"AI analysis failed: {exc}")
            data = self._fallback_analysis(error_message)

        if not isinstance(data, dict):
            data = self._fallback_analysis(error_message)

        return BugReport(
            id=generate_id("bug"),
            test_name=test_name,
            severity=data.get("severity", "medium"),
            category=data.get("category", "other"),
            title=data.get("title", f"Test failure: {test_name}"),
            description=data.get("description", error_message),
            root_cause=data.get("root_cause", "Unknown"),
            steps_to_reproduce=data.get("steps_to_reproduce", [failed_step]),
            expected_behaviour=data.get("expected_behaviour", "Test should pass"),
            actual_behaviour=data.get("actual_behaviour", error_message),
            fix_suggestions=data.get("fix_suggestions", ["Review the failing element"]),
            affected_locator=locator or None,
            screenshot_path=screenshot_path,
            page_url=page_url,
            tags=data.get("tags", []),
        )

    async def analyze_with_screenshot(
        self,
        test_name: str,
        failed_step: str,
        error_message: str,
        page_url: str,
        screenshot_path: str,
        locator: str = "",
    ) -> BugReport:
        """Analyze failure using vision AI to examine the screenshot.

        Args:
            test_name: Name of the failing test.
            failed_step: Step that failed.
            error_message: Error message.
            page_url: URL where failure occurred.
            screenshot_path: Path to the failure screenshot.
            locator: Element locator.

        Returns:
            ``BugReport`` enriched with visual analysis.
        """
        vision_prompt = f"""
This is a screenshot captured at the moment a Playwright test failed.

Test: {test_name}
Step: {failed_step}
Error: {error_message}
URL: {page_url}
Locator: {locator or 'N/A'}

Analyze the screenshot:
1. What visual state is the page in?
2. Is the expected element visible?
3. Are there any error messages, spinners, modals, or overlays?
4. What is likely the cause of the test failure?

Then return the same JSON bug report schema.
"""
        try:
            raw = await self.llm.complete_with_image(vision_prompt, screenshot_path)
            data = extract_json_from_llm_response(raw)
            if not isinstance(data, dict):
                raise ValueError("Bad vision response")
        except Exception as exc:
            logger.warning(f"Vision analysis failed ({exc}), falling back to text analysis")
            return await self.analyze(
                test_name, failed_step, error_message, page_url, locator,
                screenshot_path=screenshot_path,
            )

        return BugReport(
            id=generate_id("bug"),
            test_name=test_name,
            severity=data.get("severity", "medium"),
            category=data.get("category", "other"),
            title=data.get("title", f"Test failure: {test_name}"),
            description=data.get("description", error_message),
            root_cause=data.get("root_cause", "See screenshot for visual state"),
            steps_to_reproduce=data.get("steps_to_reproduce", []),
            expected_behaviour=data.get("expected_behaviour", ""),
            actual_behaviour=data.get("actual_behaviour", error_message),
            fix_suggestions=data.get("fix_suggestions", []),
            affected_locator=locator or None,
            screenshot_path=screenshot_path,
            page_url=page_url,
            tags=data.get("tags", ["visual"]),
        )

    @staticmethod
    def _fallback_analysis(error_message: str) -> Dict:
        """Produce a rule-based analysis when AI is unavailable."""
        error_lower = error_message.lower()
        if "timeout" in error_lower:
            return {
                "severity": "high",
                "category": "timeout",
                "title": "Element timeout — element not found within timeout",
                "description": "Test timed out waiting for an element",
                "root_cause": "Element locator no longer matches any element on the page",
                "steps_to_reproduce": ["Run the failing test"],
                "expected_behaviour": "Element should be present within timeout",
                "actual_behaviour": f"Timed out: {error_message[:200]}",
                "fix_suggestions": [
                    "Check if the locator is still valid",
                    "Increase element timeout",
                    "Enable self-healing",
                ],
                "tags": ["timeout", "locator"],
            }
        if "navigation" in error_lower or "net::" in error_lower:
            return {
                "severity": "critical",
                "category": "navigation_error",
                "title": "Navigation error — page failed to load",
                "description": "Page navigation failed",
                "root_cause": "Target URL unreachable or returned error status",
                "steps_to_reproduce": ["Navigate to the URL"],
                "expected_behaviour": "Page loads successfully",
                "actual_behaviour": error_message[:200],
                "fix_suggestions": [
                    "Verify the URL is correct and the server is running",
                    "Check network connectivity",
                ],
                "tags": ["navigation", "network"],
            }
        return {
            "severity": "medium",
            "category": "other",
            "title": "Test failure",
            "description": error_message[:300],
            "root_cause": "See error message",
            "steps_to_reproduce": ["Reproduce the test"],
            "expected_behaviour": "Test passes",
            "actual_behaviour": error_message[:200],
            "fix_suggestions": ["Investigate the error message"],
            "tags": [],
        }
