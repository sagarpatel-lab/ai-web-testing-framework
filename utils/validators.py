"""Input validation utilities."""

import re
from typing import Optional


def validate_url(url: str) -> tuple[bool, Optional[str]]:
    """Validate a URL format.

    Args:
        url: URL string to validate.

    Returns:
        Tuple of (is_valid, error_message).
    """
    if not url:
        return False, "URL cannot be empty"
    pattern = re.compile(
        r"^https?://"
        r"(?:[a-zA-Z0-9\-]+\.)+[a-zA-Z]{2,}"
        r"(?::\d{1,5})?"
        r"(?:/[^\s]*)?"
        r"$"
    )
    if not pattern.match(url):
        return False, f"Invalid URL format: {url!r}"
    return True, None


def validate_locator(locator: str) -> tuple[bool, Optional[str]]:
    """Validate a CSS or XPath locator string.

    Args:
        locator: Locator string to validate.

    Returns:
        Tuple of (is_valid, error_message).
    """
    if not locator or not locator.strip():
        return False, "Locator cannot be empty"
    if len(locator) > 1000:
        return False, "Locator too long (max 1000 chars)"
    return True, None


def validate_browser(browser: str) -> tuple[bool, Optional[str]]:
    """Validate a browser name.

    Args:
        browser: Browser name string.

    Returns:
        Tuple of (is_valid, error_message).
    """
    supported = {"chromium", "firefox", "webkit"}
    if browser.lower() not in supported:
        return False, f"Browser {browser!r} not supported. Use: {supported}"
    return True, None


def validate_test_config(config: dict) -> tuple[bool, list[str]]:
    """Validate a test configuration dictionary.

    Args:
        config: Test configuration dict.

    Returns:
        Tuple of (is_valid, list_of_errors).
    """
    errors = []

    if "name" not in config or not config["name"]:
        errors.append("Test config must have a 'name' field")

    if "steps" not in config and "url" not in config:
        errors.append("Test config must have either 'url' or 'steps'")

    if "steps" in config:
        for i, step in enumerate(config["steps"]):
            if "action" not in step:
                errors.append(f"Step {i} is missing 'action' field")

    return len(errors) == 0, errors
