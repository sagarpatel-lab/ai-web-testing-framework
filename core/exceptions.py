"""Custom exceptions for the AI Web Testing Framework."""


class AIWebTestingError(Exception):
    """Base exception for all framework errors."""

    def __init__(self, message: str, details: dict | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.details = details or {}

    def __str__(self) -> str:
        if self.details:
            return f"{self.message} | {self.details}"
        return self.message


class BrowserError(AIWebTestingError):
    """Raised when browser cannot be launched or crashes."""


class ElementNotFoundError(AIWebTestingError):
    """Raised when an element cannot be located after all strategies."""

    def __init__(self, message: str, locator: str = "", page_url: str = "", **kwargs) -> None:
        super().__init__(message, **kwargs)
        self.locator = locator
        self.page_url = page_url


class SelfHealingFailedError(AIWebTestingError):
    """Raised when self-healing cannot find an alternative locator."""

    def __init__(self, message: str, original_locator: str = "", attempts: int = 0, **kwargs) -> None:
        super().__init__(message, **kwargs)
        self.original_locator = original_locator
        self.attempts = attempts


class TestExecutionError(AIWebTestingError):
    """Raised when a test step fails to execute."""

    def __init__(self, message: str, step: str = "", screenshot_path: str = "", **kwargs) -> None:
        super().__init__(message, **kwargs)
        self.step = step
        self.screenshot_path = screenshot_path


class LocatorError(AIWebTestingError):
    """Raised when a locator is malformed or unsupported."""


class VisualRegressionError(AIWebTestingError):
    """Raised when visual comparison exceeds the threshold."""

    def __init__(self, message: str, diff_percent: float = 0.0, **kwargs) -> None:
        super().__init__(message, **kwargs)
        self.diff_percent = diff_percent


class ConfigurationError(AIWebTestingError):
    """Raised when framework configuration is missing or invalid."""


class ScreenshotError(AIWebTestingError):
    """Raised when screenshot capture fails."""


class AIProviderError(AIWebTestingError):
    """Raised when an AI provider call fails."""

    def __init__(self, message: str, provider: str = "unknown", **kwargs) -> None:
        super().__init__(message, **kwargs)
        self.provider = provider


class NavigationError(AIWebTestingError):
    """Raised when page navigation fails."""

    def __init__(self, message: str, url: str = "", **kwargs) -> None:
        super().__init__(message, **kwargs)
        self.url = url


class AssertionFailedError(AIWebTestingError):
    """Raised when a UI assertion fails."""

    def __init__(self, message: str, expected: str = "", actual: str = "", **kwargs) -> None:
        super().__init__(message, **kwargs)
        self.expected = expected
        self.actual = actual

class FrameworkError(Exception):
    """Base framework exception."""


class AIProviderError(FrameworkError):
    def __init__(self, message: str, provider: str = "unknown") -> None:
        super().__init__(message)
        self.provider = provider


class LoginPageError(FrameworkError):
    """Raised when the page is not a usable login page."""


class SelectorResolutionError(FrameworkError):
    """Raised when no usable selector can be resolved."""


class ConfigurationError(FrameworkError):
    """Raised when required settings are missing."""


class NavigationError(FrameworkError):
    """Raised when page navigation fails."""
