"""AI-powered test script generator.

Takes a URL + description and produces complete, runnable pytest test files.
"""

import logging
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from config.settings import Settings
from ai.llm_manager import LLMManager
from utils.helpers import extract_json_from_llm_response, generate_id, sanitize_filename
import json

logger = logging.getLogger(__name__)


@dataclass
class GeneratedTest:
    """A single AI-generated test case."""
    id: str
    name: str
    description: str
    url: str
    steps: List[Dict[str, Any]]
    assertions: List[Dict[str, Any]]
    tags: List[str] = field(default_factory=list)
    priority: str = "medium"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "url": self.url,
            "steps": self.steps,
            "assertions": self.assertions,
            "tags": self.tags,
            "priority": self.priority,
        }


@dataclass
class TestSuite:
    """A collection of AI-generated test cases."""
    id: str
    name: str
    url: str
    description: str
    tests: List[GeneratedTest] = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "url": self.url,
            "description": self.description,
            "tests": [t.to_dict() for t in self.tests],
            "created_at": self.created_at,
        }


_GENERATION_PROMPT = """
You are creating automated Playwright test cases for a real web application.

Target URL: {url}
Application Description: {description}
Test Types to Generate: {test_types}

Page DOM Context:
{dom_context}

Generate a JSON array of test cases. Each test case must follow this exact schema:
{{
  "name": "descriptive test name",
  "description": "what this test verifies",
  "priority": "high|medium|low",
  "tags": ["smoke", "ui", "regression"],
  "steps": [
    {{
      "action": "navigate|click|type|fill|select|hover|wait|scroll|assert_visible|assert_text|assert_url|assert_title|press_key",
      "locator": "CSS selector, XPath, or role-based selector",
      "value": "text to type or option to select (optional)",
      "description": "human-readable step description"
    }}
  ],
  "assertions": [
    {{
      "type": "visible|text|url|title|count|enabled|checked",
      "locator": "element selector (if type is visible/text/count/enabled/checked)",
      "expected": "expected value",
      "description": "what we are asserting"
    }}
  ]
}}

Test Types Guidelines:
- smoke: 1-2 critical path tests (login, main page loads)
- functional: User flows (CRUD operations, form submissions, navigation)
- negative: Invalid inputs, error states, boundary conditions
- accessibility: Keyboard navigation, ARIA attributes, contrast
- edge_case: Extreme inputs, network conditions, multi-step scenarios

Rules:
1. Prefer data-testid, aria-label, and role-based locators over fragile CSS classes
2. Always include a navigation step at the start
3. Add waits after actions that trigger navigation or async loading
4. Each test should be independently runnable (no shared state)
5. Generate ONLY {count} short and simple test cases.
6. Keep steps minimal and avoid long explanations.
7. Return ONLY a valid JSON array, no explanation text
"""


class AITestGenerator:
    """Generates complete test suites from natural language descriptions.

    Args:
        settings: Framework settings instance.
        llm: LLM manager for AI calls.
    """

    def __init__(self, settings: Settings, llm: LLMManager) -> None:
        self.settings = settings
        self.llm = llm

    async def generate_from_url(
        self,
        url: str,
        description: str,
        test_types: Optional[List[str]] = None,
        count: int = 1,
        dom_context: str = "",
    ) -> TestSuite:
        """Generate a complete test suite for a URL.

        Args:
            url: Target URL to generate tests for.
            description: Natural language description of what to test.
            test_types: List of test types to generate.
            count: Number of test cases to generate.
            dom_context: Optional DOM snapshot for better context.

        Returns:
            A populated ``TestSuite`` object.
        """
        test_types = test_types or ["smoke", "functional", "negative"]
        logger.info(f"Generating {count} test cases for: {url}")

        # ✅ LIMIT DOM SIZE (CRITICAL FIX)
        MAX_DOM_LENGTH = 2000
        safe_dom = (dom_context or "Not available — use common sense about the page.")[:MAX_DOM_LENGTH]

        prompt = _GENERATION_PROMPT.format(
            url=url,
            description=description,
            test_types=", ".join(test_types),
            dom_context=safe_dom,
            count=count,
        )

        raw = await self.llm.complete(prompt)
        parsed = extract_json_from_llm_response(raw)

        suite = TestSuite(
            id=generate_id("suite"),
            name=f"AI Generated: {description[:50]}",
            url=url,
            description=description,
        )

        if isinstance(parsed, list):
            for item in parsed:
                suite.tests.append(self._parse_test(item, url))
        else:
            logger.error(f"Unexpected AI response format: {type(parsed)}")

        logger.info(f"Generated {len(suite.tests)} test cases")
        return suite

    async def generate_from_screenshot(
        self,
        url: str,
        screenshot_path: str,
        description: str,
        count: int = 8,
    ) -> TestSuite:
        """Generate tests by visually analyzing a screenshot.

        Args:
            url: Target URL.
            screenshot_path: Path to the page screenshot.
            description: What to test on this page.
            count: Number of test cases to generate.

        Returns:
            Populated ``TestSuite``.
        """
        logger.info(f"Generating tests from screenshot: {screenshot_path}")

        vision_prompt = f"""
Analyze this screenshot of a web page at {url}.
The user wants to test: {description}

Generate {count} Playwright test cases covering the visible UI elements.
Return the same JSON array schema as described.
Focus on: forms, buttons, links, navigation, inputs visible in the screenshot.
"""
        raw = await self.llm.complete_with_image(vision_prompt, screenshot_path)
        parsed = extract_json_from_llm_response(raw)

        suite = TestSuite(
            id=generate_id("suite"),
            name=f"Visual AI: {description[:50]}",
            url=url,
            description=description,
        )
        if isinstance(parsed, list):
            for item in parsed:
                suite.tests.append(self._parse_test(item, url))
        return suite

    async def generate_pytest_file(
        self, suite: TestSuite, output_path: Optional[str] = None
    ) -> str:
        """Convert a TestSuite into a complete pytest file.

        Args:
            suite: Generated test suite.
            output_path: Optional path to write the file.

        Returns:
            Path to the written pytest file.
        """
        code = self._suite_to_pytest_code(suite)
        path = output_path or f"examples/ai_generated_{sanitize_filename(suite.name)[:40]}.py"
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w") as f:
            f.write(code)
        logger.info(f"Pytest file written: {path}")
        return path

    def _parse_test(self, data: Dict[str, Any], default_url: str) -> GeneratedTest:
        return GeneratedTest(
            id=generate_id("tc"),
            name=data.get("name", "Unnamed Test"),
            description=data.get("description", ""),
            url=data.get("url", default_url),
            steps=data.get("steps", []),
            assertions=data.get("assertions", []),
            tags=data.get("tags", []),
            priority=data.get("priority", "medium"),
        )

    def _suite_to_pytest_code(self, suite: TestSuite) -> str:
        """Render a TestSuite as a pytest Python file string."""
        lines = [
            '"""',
            f"AI-Generated Test Suite: {suite.name}",
            f"URL: {suite.url}",
            f"Generated: {suite.created_at}",
            f"Tests: {len(suite.tests)}",
            '"""',
            "",
            "import pytest",
            "from playwright.async_api import Page, expect",
            "",
        ]

        for test in suite.tests:
            tags_str = ", ".join(f'pytest.mark.{t}' for t in test.tags if t)
            if tags_str:
                lines.append(f"@{tags_str}")
            lines.append("@pytest.mark.ai_generated")
            lines.append("@pytest.mark.asyncio")

            func_name = "test_" + sanitize_filename(test.name.lower()).replace(" ", "_")[:50]
            lines.append(f"async def {func_name}(page: Page) -> None:")
            lines.append(f'    """{test.description}"""')

            for step in test.steps:
                action = step.get("action", "")
                locator = step.get("locator", "")
                value = step.get("value", "")
                desc = step.get("description", "")
                if desc:
                    lines.append(f"    # {desc}")
                if action == "navigate":
                    lines.append(f'    await page.goto("{locator or suite.url}")')
                elif action == "click":
                    lines.append(f'    await page.locator("{locator}").click()')
                elif action in ("type", "fill"):
                    lines.append(f'    await page.locator("{locator}").fill("{value}")')
                elif action == "select":
                    lines.append(f'    await page.locator("{locator}").select_option("{value}")')
                elif action == "hover":
                    lines.append(f'    await page.locator("{locator}").hover()')
                elif action == "press_key":
                    lines.append(f'    await page.keyboard.press("{value}")')
                elif action == "scroll":
                    lines.append(f'    await page.locator("{locator}").scroll_into_view_if_needed()')
                elif action == "wait":
                    lines.append('    await page.wait_for_load_state("networkidle")')
                elif action == "assert_visible":
                    lines.append(f'    await expect(page.locator("{locator}")).to_be_visible()')
                elif action == "assert_text":
                    lines.append(f'    await expect(page.locator("{locator}")).to_contain_text("{value}")')
                elif action == "assert_url":
                    lines.append(f'    assert "{value}" in page.url')
                elif action == "assert_title":
                    lines.append(f'    await expect(page).to_have_title("{value}")')

            for assertion in test.assertions:
                a_type = assertion.get("type", "")
                a_locator = assertion.get("locator", "")
                a_expected = assertion.get("expected", "")
                a_desc = assertion.get("description", "")
                if a_desc:
                    lines.append(f"    # Assert: {a_desc}")
                if a_type == "visible":
                    lines.append(f'    await expect(page.locator("{a_locator}")).to_be_visible()')
                elif a_type == "text":
                    lines.append(f'    await expect(page.locator("{a_locator}")).to_contain_text("{a_expected}")')
                elif a_type == "url":
                    lines.append(f'    assert "{a_expected}" in page.url')
                elif a_type == "title":
                    lines.append(f'    await expect(page).to_have_title("{a_expected}")')
                elif a_type == "count":
                    lines.append(f'    await expect(page.locator("{a_locator}")).to_have_count({a_expected})')
                elif a_type == "enabled":
                    lines.append(f'    await expect(page.locator("{a_locator}")).to_be_enabled()')

            lines.append("")

        return "\n".join(lines)
