from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from enum import Enum


class Environment(str, Enum):
    """Supported test environments"""
    OPSSITE = "opssite"
    DEVSITE = "devsite"
    STAGING = "staging"
    PRODUCTION = "production"


class TestType(str, Enum):
    """Supported test types"""
    SMOKE = "smoke"
    INTEGRATION = "integration"
    SANITY = "sanity"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # General
    log_level: str = "INFO"
    browser: str = "chromium"
    headless: bool = False  # Show browser window
    navigation_timeout_ms: int = 120000  # 120 seconds for navigation
    assertion_timeout_ms: int = 60000  # 60 seconds for assertions
    slow_motion_ms: int = 2000  # 2-second delay between steps for visibility

    # Environment Selection
    test_environment: str = "opssite"  # opssite, devsite, staging, production
    test_types: str = "smoke"  # comma-separated: smoke, integration, sanity

    # AI
    default_ai_provider: str = "ollama"
    enable_ollama: bool = True
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.1:8b"
    ai_temperature: float = 0.1
    ai_max_tokens: int = 1200
    ai_timeout_seconds: int = 120

    # Disable other providers by default
    openai_api_key: str = ""
    anthropic_api_key: str = ""
    google_api_key: str = ""

    # Environment URLs (default URLs for each environment)
    opssite_url: str = "https://opssite.workpulse.com/Home/Dashboard"
    devsite_url: str = "https://devsite.workpulse.com/Home/Dashboard"
    staging_url: str = "https://site-staging.workpulse.com/Home/Dashboard"
    production_url: str = "https://site.workpulse.com/Home/Dashboard"

    # OPSSite Credentials
    opssite_username: str = ""
    opssite_password: str = ""
    opssite_accessid: str = ""

    # DevSite Credentials
    devsite_username: str = ""
    devsite_password: str = ""
    devsite_accessid: str = ""

    # Staging Credentials
    staging_username: str = ""
    staging_password: str = ""
    staging_accessid: str = ""

    # Production Credentials
    production_username: str = ""
    production_password: str = ""
    production_accessid: str = ""

    # Selector overrides (can be environment-specific if needed)
    login_username_selector: str = ""
    login_password_selector: str = ""
    login_accessid_selector: str = ""
    login_submit_selector: str = ""

    # Success detection
    login_success_url_contains: str = "Home/Dashboard"
    login_success_selector: str = ""
    login_success_text: str = ""

    # Failure detection
    login_error_text: str = "invalid"

    # Reports / artifacts
    artifacts_dir: str = "artifacts"
    report_dir: str = "reports"
    report_formats: str = "html,json,pdf"

    @property
    def report_formats_list(self) -> list:
        return [f.strip().lower() for f in self.report_formats.split(",")]

    @property
    def test_types_list(self) -> list:
        """Get list of test types to run"""
        return [t.strip().lower() for t in self.test_types.split(",")]

    def get_credentials_for_environment(self, env: str) -> dict:
        """Get credentials for the specified environment"""
        env_lower = env.lower()
        if env_lower == "opssite":
            return {
                "url": self.opssite_url,
                "username": self.opssite_username,
                "password": self.opssite_password,
                "accessid": self.opssite_accessid,
            }
        elif env_lower == "devsite":
            return {
                "url": self.devsite_url,
                "username": self.devsite_username,
                "password": self.devsite_password,
                "accessid": self.devsite_accessid,
            }
        elif env_lower == "staging":
            return {
                "url": self.staging_url,
                "username": self.staging_username,
                "password": self.staging_password,
                "accessid": self.staging_accessid,
            }
        elif env_lower == "production":
            return {
                "url": self.production_url,
                "username": self.production_username,
                "password": self.production_password,
                "accessid": self.production_accessid,
            }
        else:
            raise ValueError(f"Unknown environment: {env}")

    def get_test_types_for_environment(self, env: str) -> list:
        """Get recommended test types for the specified environment"""
        env_lower = env.lower()
        if env_lower in ("opssite", "devsite"):
            return ["smoke", "integration"]
        elif env_lower in ("staging", "production"):
            return ["smoke", "sanity"]
        else:
            return ["smoke"]


@lru_cache
def get_settings() -> Settings:
    return Settings()
