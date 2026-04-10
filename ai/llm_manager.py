"""Unified LLM manager — Ollama-first, with strict JSON handling and safe fallback."""

import asyncio
import base64
import json
import logging
import re
from typing import Dict, List, Optional

import httpx

from config.settings import Settings
from core.exceptions import AIProviderError

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = (
    "You are an expert web UI test engineer specializing in Playwright automation, "
    "stable selectors, accessibility, and test design. "
    "When structured output is requested, return valid JSON only."
)


class LLMManager:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._usage: Dict[str, int] = {
            "ollama": 0,
            "openai": 0,
            "anthropic": 0,
            "google": 0,
        }

    async def complete(
        self,
        prompt: str,
        system: str = SYSTEM_PROMPT,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        strict_json: bool = True,
        fallback_text: Optional[str] = None,
    ) -> str:
        temperature = temperature if temperature is not None else self.settings.ai_temperature
        max_tokens = max_tokens if max_tokens is not None else self.settings.ai_max_tokens

        providers = self._get_provider_order()
        last_error: Optional[Exception] = None
        error_chain: List[str] = []

        if not providers:
            if fallback_text is not None:
                logger.warning("No enabled AI providers found, using fallback text.")
                return fallback_text
            raise AIProviderError("No enabled AI providers configured.", provider="all")

        for provider in providers:
            try:
                raw = await asyncio.wait_for(
                    self._call(provider, prompt, system, temperature, max_tokens),
                    timeout=self.settings.ai_timeout_seconds,
                )

                cleaned = (raw or "").strip()
                if not cleaned:
                    raise AIProviderError("Empty response from provider", provider=provider)

                result = self._ensure_json(cleaned) if strict_json else cleaned

                self._usage[provider] += 1
                logger.info("✅ Response from %s", provider)
                return result

            except Exception as exc:
                last_error = exc
                msg = f"{provider}: {exc}"
                error_chain.append(msg)
                logger.exception("❌ Provider %s failed", provider)

        if fallback_text is not None:
            logger.warning("All AI providers failed. Using fallback text. Errors: %s", " | ".join(error_chain))
            return fallback_text

        raise AIProviderError(
            f"All AI providers failed. Errors: {' | '.join(error_chain)}. Last error: {last_error}",
            provider="all",
        )

    def _get_provider_order(self) -> List[str]:
        order: List[str] = []

        # Ollama first by design
        if getattr(self.settings, "enable_ollama", True):
            order.append("ollama")

        # Keep these disabled unless you explicitly want them back later
        # if self.settings.openai_api_key:
        #     order.append("openai")
        # if self.settings.anthropic_api_key:
        #     order.append("anthropic")
        # if self.settings.google_api_key:
        #     order.append("google")

        return sorted(order, key=lambda p: self._usage.get(p, 0))

    async def _call(
        self,
        provider: str,
        prompt: str,
        system: str,
        temperature: float,
        max_tokens: int,
    ) -> str:
        if provider == "ollama":
            return await self._ollama_text(prompt, system, temperature, max_tokens)

        raise AIProviderError(f"Unknown or disabled provider: {provider}", provider=provider)

    async def _ollama_text(
        self,
        prompt: str,
        system: str,
        temperature: float,
        max_tokens: int,
    ) -> str:
        full_prompt = f"{system}\n\n{prompt}"

        payload = {
            "model": getattr(self.settings, "ollama_model", "llama3.1:8b"),
            "prompt": full_prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
            },
        }

        url = f"{self.settings.ollama_base_url.rstrip('/')}/api/generate"

        async with httpx.AsyncClient(timeout=self.settings.ai_timeout_seconds) as client:
            response = await client.post(url, json=payload)

        if response.status_code != 200:
            raise AIProviderError(
                f"Ollama returned HTTP {response.status_code}: {response.text[:500]}",
                provider="ollama",
            )

        data = response.json()
        text = data.get("response", "")

        if not text:
            raise AIProviderError("Ollama response did not contain 'response' text", provider="ollama")

        return text

    def _ensure_json(self, text: str) -> str:
        candidate = self._extract_json_candidate(text)
        try:
            json.loads(candidate)
            return candidate
        except Exception as exc:
            raise AIProviderError(
                f"Model did not return valid JSON. Raw output: {text[:500]}",
                provider="json",
            ) from exc

    def _extract_json_candidate(self, text: str) -> str:
        cleaned = text.strip()

        # remove fenced markdown
        if cleaned.startswith("```"):
            cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
            cleaned = re.sub(r"\s*```$", "", cleaned)

        # exact JSON
        try:
            json.loads(cleaned)
            return cleaned
        except Exception:
            pass

        # try object substring
        first_obj = cleaned.find("{")
        last_obj = cleaned.rfind("}")
        if first_obj != -1 and last_obj != -1 and last_obj > first_obj:
            candidate = cleaned[first_obj:last_obj + 1]
            try:
                json.loads(candidate)
                return candidate
            except Exception:
                pass

        # try array substring
        first_arr = cleaned.find("[")
        last_arr = cleaned.rfind("]")
        if first_arr != -1 and last_arr != -1 and last_arr > first_arr:
            candidate = cleaned[first_arr:last_arr + 1]
            try:
                json.loads(candidate)
                return candidate
            except Exception:
                pass

        raise AIProviderError("Unable to extract valid JSON from model output", provider="json")

    @staticmethod
    def _encode_image(path: str) -> str:
        with open(path, "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")

    @property
    def usage_stats(self) -> Dict[str, int]:
        return dict(self._usage)
