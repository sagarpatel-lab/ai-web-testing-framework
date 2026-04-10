"""DOM structure analysis — extracts page context for AI prompts."""

import json
import logging
from typing import Any, Dict, List, Optional

from playwright.async_api import Page

logger = logging.getLogger(__name__)

_DOM_EXTRACTION_SCRIPT = """() => {
    function extractNode(el, depth = 0) {
        if (depth > 5) return null;
        const rect = el.getBoundingClientRect();
        const visible = rect.width > 0 && rect.height > 0 &&
                        window.getComputedStyle(el).visibility !== 'hidden' &&
                        window.getComputedStyle(el).display !== 'none';
        const info = {
            tag: el.tagName.toLowerCase(),
            id: el.id || null,
            className: el.className || null,
            text: (el.textContent || '').trim().slice(0, 120),
            type: el.type || null,
            name: el.name || null,
            placeholder: el.placeholder || null,
            ariaLabel: el.getAttribute('aria-label'),
            ariaRole: el.getAttribute('role'),
            dataTestId: el.getAttribute('data-testid'),
            href: el.tagName === 'A' ? el.getAttribute('href') : null,
            value: el.value || null,
            visible,
            x: Math.round(rect.x),
            y: Math.round(rect.y),
            width: Math.round(rect.width),
            height: Math.round(rect.height),
        };
        return info;
    }

    const interactable = Array.from(
        document.querySelectorAll(
            'input, button, a, select, textarea, [role], [data-testid], [aria-label], h1, h2, h3, label, form'
        )
    ).map(el => extractNode(el)).filter(Boolean);

    return {
        url: window.location.href,
        title: document.title,
        elements: interactable.slice(0, 200),
        forms: Array.from(document.forms).map(f => ({
            id: f.id,
            name: f.name,
            action: f.action,
            method: f.method,
            fieldCount: f.elements.length,
        })),
    };
}"""


class DOMAnalyzer:
    """Analyzes the current DOM and extracts structured information.

    Used by AI modules to provide page context for prompt building.

    Args:
        page: Active Playwright page.
    """

    def __init__(self, page: Page) -> None:
        self.page = page

    async def extract(self) -> Dict[str, Any]:
        """Extract full page structure as a dict.

        Returns:
            Dict with url, title, elements list, and forms list.
        """
        try:
            data = await self.page.evaluate(_DOM_EXTRACTION_SCRIPT)
            logger.debug(f"DOM extracted: {len(data.get('elements', []))} elements")
            return data
        except Exception as exc:
            logger.error(f"DOM extraction failed: {exc}")
            return {"url": self.page.url, "title": "", "elements": [], "forms": []}

    async def extract_as_text(self, max_elements: int = 80) -> str:
        """Extract DOM info as a compact text string for LLM prompts.

        Args:
            max_elements: Maximum number of elements to include.

        Returns:
            Compact text representation of the page structure.
        """
        data = await self.extract()
        lines = [
            f"URL: {data.get('url', 'unknown')}",
            f"Title: {data.get('title', 'unknown')}",
            "",
            "INTERACTABLE ELEMENTS:",
        ]
        for el in data.get("elements", [])[:max_elements]:
            parts = [f"<{el['tag']}"]
            if el.get("id"):
                parts.append(f"id={el['id']!r}")
            if el.get("name"):
                parts.append(f"name={el['name']!r}")
            if el.get("type"):
                parts.append(f"type={el['type']!r}")
            if el.get("ariaLabel"):
                parts.append(f"aria-label={el['ariaLabel']!r}")
            if el.get("dataTestId"):
                parts.append(f"data-testid={el['dataTestId']!r}")
            if el.get("placeholder"):
                parts.append(f"placeholder={el['placeholder']!r}")
            parts.append(">")
            if el.get("text"):
                parts.append(f" text={el['text'][:60]!r}")
            if el.get("visible"):
                parts.append(" [VISIBLE]")
            lines.append(" ".join(parts))

        if data.get("forms"):
            lines.append("")
            lines.append("FORMS:")
            for form in data["forms"]:
                lines.append(
                    f"  form id={form.get('id')!r} action={form.get('action')!r} "
                    f"fields={form.get('fieldCount')}"
                )
        return "\n".join(lines)

    async def find_matching_elements(
        self, description: str, max_results: int = 5
    ) -> List[Dict[str, Any]]:
        """Find elements that semantically match a description using fuzzy matching.

        Args:
            description: Natural language description of the element.
            max_results: Maximum number of results.

        Returns:
            List of element dicts ranked by relevance.
        """
        try:
            from fuzzywuzzy import fuzz
        except ImportError:
            logger.warning("fuzzywuzzy not installed — returning empty matches")
            return []

        data = await self.extract()
        description_lower = description.lower()
        scored = []

        for el in data.get("elements", []):
            score = 0
            candidates = [
                el.get("text", "") or "",
                el.get("ariaLabel", "") or "",
                el.get("placeholder", "") or "",
                el.get("name", "") or "",
                el.get("id", "") or "",
                el.get("dataTestId", "") or "",
            ]
            for candidate in candidates:
                if candidate:
                    ratio = fuzz.partial_ratio(description_lower, candidate.lower())
                    score = max(score, ratio)

            if score > 40:
                scored.append((score, el))

        scored.sort(key=lambda x: x[0], reverse=True)
        return [el for _, el in scored[:max_results]]
