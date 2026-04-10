"""RetryHandler — context-aware retry logic for test actions."""

import asyncio
import logging
from typing import Callable, Optional, Type, Tuple

logger = logging.getLogger(__name__)


class RetryHandler:
    """Executes async callables with configurable retry behaviour.

    Supports exponential backoff, custom exception filtering, and detailed
    attempt logging for debugging flaky tests.

    Args:
        max_attempts: Total attempts including the first try.
        base_delay: Initial delay in seconds between attempts.
        backoff_factor: Multiplier applied to delay after each failure.
        exceptions: Exception types that trigger a retry.
    """

    def __init__(
        self,
        max_attempts: int = 3,
        base_delay: float = 1.0,
        backoff_factor: float = 1.5,
        exceptions: Tuple[Type[Exception], ...] = (Exception,),
    ) -> None:
        self.max_attempts = max_attempts
        self.base_delay = base_delay
        self.backoff_factor = backoff_factor
        self.exceptions = exceptions

    async def execute(
        self,
        func: Callable,
        *args,
        label: str = "action",
        **kwargs,
    ):
        """Execute an async function with retry logic.

        Args:
            func: Async callable to execute.
            *args: Positional arguments passed to the function.
            label: Human-readable name for log messages.
            **kwargs: Keyword arguments passed to the function.

        Returns:
            Return value of ``func`` on success.

        Raises:
            Last exception raised if all attempts fail.
        """
        last_exc: Optional[Exception] = None
        delay = self.base_delay

        for attempt in range(1, self.max_attempts + 1):
            try:
                result = await func(*args, **kwargs)
                if attempt > 1:
                    logger.info(f"[{label}] Succeeded on attempt {attempt}")
                return result
            except self.exceptions as exc:
                last_exc = exc
                if attempt < self.max_attempts:
                    logger.warning(
                        f"[{label}] Attempt {attempt}/{self.max_attempts} failed: {exc}. "
                        f"Retrying in {delay:.1f}s..."
                    )
                    await asyncio.sleep(delay)
                    delay *= self.backoff_factor
                else:
                    logger.error(
                        f"[{label}] All {self.max_attempts} attempts failed. "
                        f"Last error: {exc}"
                    )

        raise last_exc

    def with_settings(
        self,
        max_attempts: Optional[int] = None,
        base_delay: Optional[float] = None,
    ) -> "RetryHandler":
        """Return a new RetryHandler with modified settings.

        Args:
            max_attempts: Override max attempts.
            base_delay: Override base delay.

        Returns:
            New ``RetryHandler`` instance.
        """
        return RetryHandler(
            max_attempts=max_attempts or self.max_attempts,
            base_delay=base_delay or self.base_delay,
            backoff_factor=self.backoff_factor,
            exceptions=self.exceptions,
        )
