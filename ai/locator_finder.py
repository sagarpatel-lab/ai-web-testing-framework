"""AI-powered locator finder — generates robust, accessible locators for any element."""

import logging
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from playwright.async_api import Page

from config.settings import Settings
from ai.llm_manager import LLMManager
from utils.helpers import extract_json_from_llm_response

logger = logging.getLogger(__name__)


@dataclass
class LocatorSuggestion:
    """A single locator suggestion with confidence and rationale."""
    locator: str
    strategy: str
    confidence: float
    reasoning: str

    def is_high_confidence(self) -> bool:
        return self.confidence >= 0.80


_LOCATOR_PROMPT = """
You are an expert at generating stable, accessible CSS/XPath selectors for web elements.

Page DOM context:
{dom_context}

Task: Generate locators for an element described as: "{element_description}"

Return a JSON array of locator suggestions, ranked by quality and resilience:
[
  {{
    "locator": "the actual selector string",
    "strategy": "data-testid|aria-label|role|css|xpath|text",
    "confidence": 0.0 to 1.0,
    "reasoning": "why this locator is good or fragile"
  }}
]

Locator quality ranking (best to worst):
1. data-testid attributes (most stable)
2. aria-label or aria-role (accessible + stable)
3. Playwright role-based: role=button[name="Submit"]
4. Unique ID: #element-id
5. Descriptive name attribute: [name="email"]
6. Stable class combinations (not utility classes like .mt-4)
7. XPath with text: //button[contains(text(),'Submit')]
8. Position-based selectors (fragile, avoid)

Return only the JSON array.
"""


class AILocatorFinder:
    """Uses AI to find the best locators for UI elements.

    When you describe an element in plain English, this class generates
    multiple ranked locator options, from most stable to most fragile.

    Args:
        settings: Framework settings instance.
        llm: LLM manager.
    """

    def __init__(self, settings: Settings, llm: LLMManager) -> None:
        self.settings = settings
        self.llm = llm

    async def find_locators(
        self,
        page: Page,
        element_description: str,
        dom_context: Optional[str] = None,
        max_suggestions: int = 5,
    ) -> List[LocatorSuggestion]:
        """Generate ranked locator suggestions for a described element.

        Args:
            page: Active Playwright page.
            element_description: Natural language description.
            dom_context: Pre-extracted DOM text (extracted if not provided).
            max_suggestions: Maximum number of suggestions to return.

        Returns:
            List of ``LocatorSuggestion`` objects, ranked by confidence.
        """
        if not dom_context:
            from utils.dom_analyzer import DOMAnalyzer
            dom_context = await DOMAnalyzer(page).extract_as_text()

        prompt = _LOCATOR_PROMPT.format(
            dom_context=dom_context[:4000],
            element_description=element_description,
        )

        try:
            raw = await self.llm.complete(prompt)
            parsed = extract_json_from_llm_response(raw)

            if not isinstance(parsed, list):
                logger.error(f"Unexpected locator response: {type(parsed)}")
                return []

            suggestions = []
            for item in parsed[:max_suggestions]:
                suggestions.append(
                    LocatorSuggestion(
                        locator=item.get("locator", ""),
                        strategy=item.get("strategy", "css"),
                        confidence=float(item.get("confidence", 0.5)),
                        reasoning=item.get("reasoning", ""),
                    )
                )
            suggestions.sort(key=lambda s: s.confidence, reverse=True)
            logger.info(
                f"Found {len(suggestions)} locator suggestions for: {element_description!r}"
            )
            return suggestions

        except Exception as exc:
            logger.error(f"Locator AI call failed: {exc}")
            return []

    async def find_and_validate(
        self,
        page: Page,
        element_description: str,
        dom_context: Optional[str] = None,
    ) -> Optional[LocatorSuggestion]:
        """Find locators and validate each one in the live page.

        Args:
            page: Active Playwright page.
            element_description: Natural language description.
            dom_context: Pre-extracted DOM text.

        Returns:
            The first validated ``LocatorSuggestion`` or None.
        """
        suggestions = await self.find_locators(page, element_description, dom_context)

        for suggestion in suggestions:
            try:
                count = await page.locator(suggestion.locator).count()
                if count > 0:
                    logger.info(
                        f"Validated locator: {suggestion.locator!r} "
                        f"({count} match, confidence={suggestion.confidence:.0%})"
                    )
                    return suggestion
            except Exception:
                pass

        logger.warning(f"No locator validated for: {element_description!r}")
        return None

    async def find_from_screenshot(
        self,
        screenshot_path: str,
        element_description: str,
    ) -> List[LocatorSuggestion]:
        """Use vision AI to identify an element from a screenshot.

        Args:
            screenshot_path: Path to the page screenshot.
            element_description: Description of the element to locate.

        Returns:
            List of ``LocatorSuggestion`` based on visual analysis.
        """
        vision_prompt = f"""
Look at this web page screenshot.
Find the UI element described as: "{element_description}"

Describe what you see and suggest the best CSS/XPath selectors to locate it.
Return a JSON array using the same locator suggestion schema.
"""
        try:
            raw = await self.llm.complete_with_image(vision_prompt, screenshot_path)
            parsed = extract_json_from_llm_response(raw)
            if isinstance(parsed, list):
                return [
                    LocatorSuggestion(
                        locator=item.get("locator", ""),
                        strategy=item.get("strategy", "css"),
                        confidence=float(item.get("confidence", 0.6)),
                        reasoning=item.get("reasoning", "Visual analysis"),
                    )
                    for item in parsed
                ]
        except Exception as exc:
            logger.error(f"Vision locator failed: {exc}")
        return []
