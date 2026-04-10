"""Self-healing locator engine.

When a locator fails (element moved, renamed, restructured), this module
automatically finds the same element using AI and fuzzy matching,
then updates the locator store so it won't fail again.
"""

import json
import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional

from playwright.async_api import Page, Locator

from config.settings import Settings
from ai.llm_manager import LLMManager
from core.exceptions import SelfHealingFailedError
from utils.helpers import extract_json_from_llm_response

logger = logging.getLogger(__name__)

HEALED_LOCATORS_FILE = "data/healed_locators.json"

_HEALING_PROMPT = """
A Playwright test is broken because this locator no longer works:
  FAILED LOCATOR: {failed_locator}
  PAGE URL: {page_url}
  PAGE TITLE: {page_title}
  ORIGINAL ELEMENT DESCRIPTION: {description}

Current page DOM:
{dom_context}

The element was originally described as: {description}

Find this element in the current DOM and return a JSON array of alternative locators:
[
  {{
    "locator": "selector",
    "strategy": "data-testid|aria|css|xpath|text",
    "confidence": 0.0-1.0,
    "explanation": "why this matches the original element"
  }}
]

Consider: the element may have been renamed, restyled, or moved.
Look for semantic equivalents — same function, different selector.
Return ONLY the JSON array.
"""


@dataclass
class HealingRecord:
    """Records a successful locator healing event."""
    original: str
    healed: str
    strategy: str
    confidence: float
    url: str
    healed_count: int = 1


class SelfHealer:
    """Automatic locator self-healing using AI fallback.

    When a test step fails due to a broken locator, ``SelfHealer`` analyzes
    the current DOM and finds the best alternative locator. Successful
    healings are persisted so the fix applies to future runs.

    Args:
        settings: Framework settings.
        llm: LLM manager.
    """

    def __init__(self, settings: Settings, llm: LLMManager) -> None:
        self.settings = settings
        self.llm = llm
        self._healed_store: Dict[str, HealingRecord] = {}
        self._load_store()

    async def heal(
        self,
        page: Page,
        failed_locator: str,
        element_description: str = "",
    ) -> Optional[Locator]:
        """Attempt to self-heal a broken locator.

        1. Check the healed locator cache first.
        2. Use fuzzy DOM matching.
        3. Call AI for semantic analysis.

        Args:
            page: Active Playwright page.
            failed_locator: The locator string that failed.
            element_description: Optional human description of the element.

        Returns:
            A valid Playwright ``Locator`` if healing succeeds, else None.

        Raises:
            SelfHealingFailedError: When all healing strategies are exhausted.
        """
        if not self.settings.self_healing:
            return None

        logger.warning(f"Self-healing triggered for: {failed_locator!r}")

        # 1. Check cache
        cached = self._get_cached(failed_locator, page.url)
        if cached:
            locator = page.locator(cached.healed)
            if await self._validate(locator):
                logger.info(f"Cache hit — healed locator: {cached.healed!r}")
                return locator

        # 2. Fuzzy DOM match
        fuzzy = await self._fuzzy_match(page, failed_locator, element_description)
        if fuzzy:
            self._save_healing(failed_locator, fuzzy, "fuzzy", 0.70, page.url)
            return page.locator(fuzzy)

        # 3. AI healing
        ai_locator = await self._ai_heal(page, failed_locator, element_description)
        if ai_locator:
            self._save_healing(failed_locator, ai_locator["locator"], ai_locator["strategy"],
                               ai_locator["confidence"], page.url)
            return page.locator(ai_locator["locator"])

        raise SelfHealingFailedError(
            f"Self-healing failed for {failed_locator!r} after all strategies",
            original_locator=failed_locator,
            attempts=self.settings.healing_max_attempts,
        )

    async def _validate(self, locator: Locator, timeout: int = 3000) -> bool:
        try:
            await locator.first.wait_for(state="attached", timeout=timeout)
            return True
        except Exception:
            return False

    async def _fuzzy_match(
        self, page: Page, failed_locator: str, description: str
    ) -> Optional[str]:
        """Try DOM fuzzy matching based on element attributes."""
        from utils.dom_analyzer import DOMAnalyzer
        from fuzzywuzzy import fuzz

        data = await DOMAnalyzer(page).extract()
        elements = data.get("elements", [])

        # Extract searchable text from the broken locator
        query = description or failed_locator.replace("#", " ").replace(".", " ").replace("-", " ")
        best_score = 0
        best_element = None

        for el in elements:
            candidates = [
                el.get("text", "") or "",
                el.get("ariaLabel", "") or "",
                el.get("id", "") or "",
                el.get("name", "") or "",
                el.get("dataTestId", "") or "",
                el.get("placeholder", "") or "",
            ]
            for candidate in candidates:
                score = fuzz.partial_ratio(query.lower(), candidate.lower())
                if score > best_score:
                    best_score = score
                    best_element = el

        if best_score >= int(self.settings.healing_confidence_threshold * 100) and best_element:
            # Build the best locator from the matched element
            if best_element.get("dataTestId"):
                return f"[data-testid='{best_element['dataTestId']}']"
            if best_element.get("id"):
                return f"#{best_element['id']}"
            if best_element.get("ariaLabel"):
                return f"[aria-label='{best_element['ariaLabel']}']"
            if best_element.get("name"):
                return f"[name='{best_element['name']}']"
            logger.info(f"Fuzzy match score={best_score} for {query!r}: {best_element}")

        return None

    async def _ai_heal(
        self, page: Page, failed_locator: str, description: str
    ) -> Optional[Dict]:
        """Use AI to find an alternative locator."""
        from utils.dom_analyzer import DOMAnalyzer

        dom_context = await DOMAnalyzer(page).extract_as_text(max_elements=60)
        prompt = _HEALING_PROMPT.format(
            failed_locator=failed_locator,
            page_url=page.url,
            page_title=await page.title(),
            description=description or "Not specified",
            dom_context=dom_context[:3000],
        )

        try:
            raw = await self.llm.complete(prompt)
            parsed = extract_json_from_llm_response(raw)
            if not isinstance(parsed, list):
                return None

            for candidate in parsed:
                locator_str = candidate.get("locator", "")
                confidence = float(candidate.get("confidence", 0.0))
                if confidence >= self.settings.healing_confidence_threshold:
                    locator = page.locator(locator_str)
                    if await self._validate(locator):
                        logger.info(f"AI healed locator: {locator_str!r} (confidence={confidence:.0%})")
                        return candidate
        except Exception as exc:
            logger.error(f"AI healing call failed: {exc}")
        return None

    def _get_cached(self, original: str, url: str) -> Optional[HealingRecord]:
        key = f"{url}::{original}"
        return self._healed_store.get(key)

    def _save_healing(
        self, original: str, healed: str, strategy: str, confidence: float, url: str
    ) -> None:
        key = f"{url}::{original}"
        if key in self._healed_store:
            self._healed_store[key].healed = healed
            self._healed_store[key].healed_count += 1
        else:
            self._healed_store[key] = HealingRecord(
                original=original,
                healed=healed,
                strategy=strategy,
                confidence=confidence,
                url=url,
            )
        self._persist_store()
        logger.info(f"Healing saved: {original!r} → {healed!r}")

    def _load_store(self) -> None:
        path = Path(HEALED_LOCATORS_FILE)
        if path.exists():
            try:
                with open(path) as f:
                    raw = json.load(f)
                for key, val in raw.items():
                    self._healed_store[key] = HealingRecord(**val)
                logger.debug(f"Loaded {len(self._healed_store)} healed locators")
            except Exception as exc:
                logger.warning(f"Could not load healed locators: {exc}")

    def _persist_store(self) -> None:
        path = Path(HEALED_LOCATORS_FILE)
        path.parent.mkdir(parents=True, exist_ok=True)
        try:
            data = {k: vars(v) for k, v in self._healed_store.items()}
            with open(path, "w") as f:
                json.dump(data, f, indent=2)
        except Exception as exc:
            logger.warning(f"Could not save healed locators: {exc}")

    @property
    def healing_stats(self) -> Dict:
        return {
            "total_healed": len(self._healed_store),
            "records": [
                {"original": v.original, "healed": v.healed, "count": v.healed_count}
                for v in self._healed_store.values()
            ],
        }
