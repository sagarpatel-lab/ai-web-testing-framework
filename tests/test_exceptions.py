"""Unit tests for custom exceptions."""

import pytest
from core.exceptions import (
    AIWebTestingError, ElementNotFoundError, SelfHealingFailedError,
    AssertionFailedError, NavigationError, AIProviderError,
)


def test_base_exception():
    exc = AIWebTestingError("test error", details={"key": "value"})
    assert "test error" in str(exc)
    assert exc.details == {"key": "value"}


def test_element_not_found_has_locator():
    exc = ElementNotFoundError("Not found", locator="#btn", page_url="https://example.com")
    assert exc.locator == "#btn"
    assert exc.page_url == "https://example.com"


def test_self_healing_failed():
    exc = SelfHealingFailedError("Healing failed", original_locator="#old", attempts=3)
    assert exc.original_locator == "#old"
    assert exc.attempts == 3


def test_assertion_failed():
    exc = AssertionFailedError("Text mismatch", expected="Hello", actual="World")
    assert exc.expected == "Hello"
    assert exc.actual == "World"


def test_navigation_error():
    exc = NavigationError("Cannot navigate", url="https://bad-url.example")
    assert exc.url == "https://bad-url.example"


def test_ai_provider_error():
    exc = AIProviderError("Key missing", provider="openai")
    assert exc.provider == "openai"
