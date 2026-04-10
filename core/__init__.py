"""Core framework engine."""
from .exceptions import (
    AIWebTestingError, BrowserError, ElementNotFoundError,
    SelfHealingFailedError, TestExecutionError, LocatorError,
    VisualRegressionError, ConfigurationError, ScreenshotError,
)
from .base_page import BasePage
from .browser_manager import BrowserManager
from .element_finder import ElementFinder
from .screenshot_manager import ScreenshotManager

__all__ = [
    "BasePage", "BrowserManager", "ElementFinder", "ScreenshotManager",
    "AIWebTestingError", "BrowserError", "ElementNotFoundError",
    "SelfHealingFailedError", "TestExecutionError", "LocatorError",
    "VisualRegressionError", "ConfigurationError", "ScreenshotError",
]
