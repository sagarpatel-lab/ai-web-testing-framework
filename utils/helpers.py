"""General-purpose helpers used across the framework."""

import json
import logging
import uuid
from datetime import datetime
from functools import wraps
from typing import Any, Callable, Optional, TypeVar

logger = logging.getLogger(__name__)

F = TypeVar("F", bound=Callable[..., Any])


def generate_id(prefix: str = "") -> str:
    """Generate a short unique identifier.

    Args:
        prefix: Optional prefix string.

    Returns:
        e.g. 'run_a1b2c3d4'
    """
    short = uuid.uuid4().hex[:8]
    return f"{prefix}_{short}" if prefix else short


def format_duration(milliseconds: float) -> str:
    """Format a duration in ms to a human-readable string.

    Args:
        milliseconds: Duration in milliseconds.

    Returns:
        e.g. '1m 23s', '450ms'
    """
    if milliseconds < 1000:
        return f"{milliseconds:.0f}ms"
    seconds = milliseconds / 1000
    if seconds < 60:
        return f"{seconds:.1f}s"
    minutes = int(seconds // 60)
    remaining = seconds % 60
    return f"{minutes}m {remaining:.0f}s"


def format_timestamp(dt: Optional[datetime] = None) -> str:
    """Format a datetime to ISO 8601 string.

    Args:
        dt: Datetime object. Defaults to now.

    Returns:
        ISO formatted timestamp string.
    """
    dt = dt or datetime.now()
    return dt.strftime("%Y-%m-%dT%H:%M:%S")


def safe_json_parse(raw: str) -> Optional[Any]:
    """Safely parse a JSON string, returning None on error.

    Args:
        raw: JSON string to parse.

    Returns:
        Parsed Python object or None.
    """
    try:
        return json.loads(raw)
    except (json.JSONDecodeError, TypeError):
        return None


def extract_json_from_llm_response(text: str) -> Optional[Any]:
    """Extract JSON from an LLM response that may contain markdown code blocks.

    Args:
        text: Raw LLM output.

    Returns:
        Parsed Python object or None.
    """
    import re

    # Try to find a ```json ... ``` block first
    match = re.search(r"```(?:json)?\s*([\s\S]+?)```", text, re.IGNORECASE)
    if match:
        return safe_json_parse(match.group(1).strip())

    # Try raw JSON parse
    return safe_json_parse(text.strip())


def truncate(text: str, max_length: int = 200, suffix: str = "...") -> str:
    """Truncate a string to a maximum length.

    Args:
        text: Input string.
        max_length: Maximum allowed length.
        suffix: Appended when text is truncated.

    Returns:
        Truncated string.
    """
    if len(text) <= max_length:
        return text
    return text[: max_length - len(suffix)] + suffix


def retry(max_attempts: int = 3, delay: float = 1.0, exceptions=(Exception,)):
    """Decorator that retries a function on specified exceptions.

    Args:
        max_attempts: Total number of attempts including the first.
        delay: Seconds to wait between attempts.
        exceptions: Exception types to catch and retry.

    Returns:
        Decorator function.
    """
    def decorator(func: F) -> F:
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            import asyncio
            last_exc = None
            for attempt in range(1, max_attempts + 1):
                try:
                    return await func(*args, **kwargs)
                except exceptions as exc:
                    last_exc = exc
                    if attempt < max_attempts:
                        logger.warning(
                            f"Attempt {attempt}/{max_attempts} failed: {exc}. "
                            f"Retrying in {delay}s..."
                        )
                        await asyncio.sleep(delay)
            raise last_exc

        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            import time
            last_exc = None
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as exc:
                    last_exc = exc
                    if attempt < max_attempts:
                        logger.warning(
                            f"Attempt {attempt}/{max_attempts} failed: {exc}. "
                            f"Retrying in {delay}s..."
                        )
                        time.sleep(delay)
            raise last_exc

        import asyncio
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        return sync_wrapper

    return decorator


def sanitize_filename(name: str) -> str:
    """Remove characters unsafe for filenames.

    Args:
        name: Input string.

    Returns:
        Safe filename string.
    """
    return "".join(c if c.isalnum() or c in "-_. " else "_" for c in name).strip()


def calculate_pass_rate(passed: int, total: int) -> float:
    """Calculate percentage pass rate.

    Args:
        passed: Number of passing tests.
        total: Total number of tests.

    Returns:
        Pass rate from 0.0 to 100.0.
    """
    if total == 0:
        return 0.0
    return round((passed / total) * 100, 2)
