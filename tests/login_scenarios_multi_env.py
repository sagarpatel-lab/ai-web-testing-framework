"""
Multi-environment and multi-test-type login scenarios.

Supports:
- Environments: opssite, devsite, staging, production
- Test Types: smoke, integration, sanity
"""

from dataclasses import dataclass
from typing import Optional, List
from enum import Enum


class TestType(str, Enum):
    """Test classification"""
    SMOKE = "smoke"
    INTEGRATION = "integration"
    SANITY = "sanity"


class Environment(str, Enum):
    """Environment classification"""
    OPSSITE = "opssite"
    DEVSITE = "devsite"
    STAGING = "staging"
    PRODUCTION = "production"


@dataclass
class LoginScenario:
    """Test scenario for login functionality"""
    id: str
    name: str
    description: str
    username: str
    password: str
    access_id: Optional[str]
    should_pass: bool
    expected_error: Optional[str] = None
    test_types: List[str] = None  # Which test types this scenario applies to
    environments: List[str] = None  # Which environments this scenario applies to

    def __post_init__(self):
        if self.test_types is None:
            self.test_types = [TestType.SMOKE.value]
        if self.environments is None:
            self.environments = [
                Environment.OPSSITE.value,
                Environment.DEVSITE.value,
                Environment.STAGING.value,
                Environment.PRODUCTION.value,
            ]


# ==================== POSITIVE TEST CASES ====================

POSITIVE_CASES = [
    LoginScenario(
        id="positive_001",
        name="Valid Login with Correct Credentials",
        description="Login with valid username, password, and access ID",
        username="",  # Will be replaced with env credentials
        password="",  # Will be replaced with env credentials
        access_id="",  # Will be replaced with env credentials
        should_pass=True,
        test_types=[TestType.SMOKE.value],
        environments=[
            Environment.OPSSITE.value,
            Environment.DEVSITE.value,
            Environment.STAGING.value,
            Environment.PRODUCTION.value,
        ],
    ),
    LoginScenario(
        id="positive_002",
        name="Valid Login with Different Access ID",
        description="Login with valid credentials but different access ID value",
        username="",
        password="",
        access_id="",
        should_pass=True,
        test_types=[TestType.INTEGRATION.value, TestType.SANITY.value],
        environments=[
            Environment.OPSSITE.value,
            Environment.DEVSITE.value,
            Environment.STAGING.value,
            Environment.PRODUCTION.value,
        ],
    ),
]

# ==================== NEGATIVE TEST CASES - SMOKE TESTS ====================

SMOKE_TEST_NEGATIVES = [
    LoginScenario(
        id="smoke_invalid_password",
        name="Invalid Password (Smoke)",
        description="Login attempt with correct username but wrong password",
        username="sagar",  # Use a sample username for negative tests
        password="WrongPassword123!",
        access_id="4444",  # Use a sample access ID
        should_pass=False,
        expected_error="authentication failed",
        test_types=[TestType.SMOKE.value],
        environments=[
            Environment.OPSSITE.value,
            Environment.DEVSITE.value,
            Environment.STAGING.value,
            Environment.PRODUCTION.value,
        ],
    ),
    LoginScenario(
        id="smoke_invalid_username",
        name="Invalid Username (Smoke)",
        description="Login attempt with non-existent username",
        username="invaliduser12345",
        password="Test123!",
        access_id="4444",
        should_pass=False,
        expected_error="authentication failed",
        test_types=[TestType.SMOKE.value],
        environments=[
            Environment.OPSSITE.value,
            Environment.DEVSITE.value,
            Environment.STAGING.value,
            Environment.PRODUCTION.value,
        ],
    ),
    LoginScenario(
        id="smoke_empty_credentials",
        name="Empty Credentials (Smoke)",
        description="Login attempt with all fields empty",
        username="",
        password="",
        access_id="",
        should_pass=False,
        expected_error="required",
        test_types=[TestType.SMOKE.value],
        environments=[
            Environment.OPSSITE.value,
            Environment.DEVSITE.value,
            Environment.STAGING.value,
            Environment.PRODUCTION.value,
        ],
    ),
]

# ==================== NEGATIVE TEST CASES - INTEGRATION TESTS ====================

INTEGRATION_TEST_NEGATIVES = [
    LoginScenario(
        id="integration_invalid_accessid",
        name="Invalid Access ID (Integration)",
        description="Login with valid credentials but invalid access ID",
        username="sagar",
        password="Test123!",
        access_id="9999",
        should_pass=False,
        expected_error="access denied",
        test_types=[TestType.INTEGRATION.value],
        environments=[Environment.OPSSITE.value, Environment.DEVSITE.value],
    ),
    LoginScenario(
        id="integration_empty_username",
        name="Empty Username (Integration)",
        description="Login attempt with empty username field",
        username="",
        password="Test123!",
        access_id="4444",
        should_pass=False,
        expected_error="required",
        test_types=[TestType.INTEGRATION.value],
        environments=[Environment.OPSSITE.value, Environment.DEVSITE.value],
    ),
    LoginScenario(
        id="integration_empty_password",
        name="Empty Password (Integration)",
        description="Login attempt with empty password field",
        username="sagar",
        password="",
        access_id="4444",
        should_pass=False,
        expected_error="required",
        test_types=[TestType.INTEGRATION.value],
        environments=[Environment.OPSSITE.value, Environment.DEVSITE.value],
    ),
    LoginScenario(
        id="integration_sql_injection",
        name="SQL Injection Attempt (Integration)",
        description="Test protection against SQL injection attacks",
        username="admin' OR '1'='1",
        password="Test123!",
        access_id="4444",
        should_pass=False,
        expected_error="authentication failed",
        test_types=[TestType.INTEGRATION.value],
        environments=[Environment.OPSSITE.value, Environment.DEVSITE.value],
    ),
    LoginScenario(
        id="integration_xss_attack",
        name="XSS Attack Attempt (Integration)",
        description="Test protection against XSS attacks",
        username="sagar",
        password="<script>alert('xss')</script>",
        access_id="4444",
        should_pass=False,
        expected_error="authentication failed",
        test_types=[TestType.INTEGRATION.value],
        environments=[Environment.OPSSITE.value, Environment.DEVSITE.value],
    ),
    LoginScenario(
        id="integration_long_input",
        name="Very Long Username (Integration)",
        description="Test boundary condition with oversized input",
        username="a" * 1000,
        password="Test123!",
        access_id="4444",
        should_pass=False,
        expected_error="validation failed",
        test_types=[TestType.INTEGRATION.value],
        environments=[Environment.OPSSITE.value, Environment.DEVSITE.value],
    ),
]

# ==================== NEGATIVE TEST CASES - SANITY TESTS ====================

SANITY_TEST_NEGATIVES = [
    LoginScenario(
        id="sanity_invalid_credentials",
        name="Invalid Credentials (Sanity)",
        description="Basic sanity check with completely wrong credentials",
        username="sanity_invalid_user",
        password="sanity_invalid_pass",
        access_id="sanity_invalid_id",
        should_pass=False,
        expected_error="authentication failed",
        test_types=[TestType.SANITY.value],
        environments=[
            Environment.STAGING.value,
            Environment.PRODUCTION.value,
        ],
    ),
    LoginScenario(
        id="sanity_empty_all_fields",
        name="Empty All Fields (Sanity)",
        description="Basic sanity check with all fields empty",
        username="",
        password="",
        access_id="",
        should_pass=False,
        expected_error="required",
        test_types=[TestType.SANITY.value],
        environments=[
            Environment.STAGING.value,
            Environment.PRODUCTION.value,
        ],
    ),
]

# ==================== SCENARIO COLLECTIONS ====================

# Scenarios by test type
SMOKE_SCENARIOS = [s for s in POSITIVE_CASES + SMOKE_TEST_NEGATIVES 
                   if TestType.SMOKE.value in s.test_types]

INTEGRATION_SCENARIOS = [s for s in POSITIVE_CASES + INTEGRATION_TEST_NEGATIVES 
                         if TestType.INTEGRATION.value in s.test_types]

SANITY_SCENARIOS = [s for s in POSITIVE_CASES + SANITY_TEST_NEGATIVES 
                    if TestType.SANITY.value in s.test_types]

# All scenarios
ALL_SCENARIOS = POSITIVE_CASES + SMOKE_TEST_NEGATIVES + INTEGRATION_TEST_NEGATIVES + SANITY_TEST_NEGATIVES

# Scenarios by environment
OPSSITE_SCENARIOS = [s for s in ALL_SCENARIOS if Environment.OPSSITE.value in s.environments]
DEVSITE_SCENARIOS = [s for s in ALL_SCENARIOS if Environment.DEVSITE.value in s.environments]
STAGING_SCENARIOS = [s for s in ALL_SCENARIOS if Environment.STAGING.value in s.environments]
PRODUCTION_SCENARIOS = [s for s in ALL_SCENARIOS if Environment.PRODUCTION.value in s.environments]


def get_scenarios_for_environment(env: str) -> list:
    """Get all scenarios applicable to an environment"""
    env_lower = env.lower()
    if env_lower == "opssite":
        return OPSSITE_SCENARIOS
    elif env_lower == "devsite":
        return DEVSITE_SCENARIOS
    elif env_lower == "staging":
        return STAGING_SCENARIOS
    elif env_lower == "production":
        return PRODUCTION_SCENARIOS
    else:
        raise ValueError(f"Unknown environment: {env}")


def get_scenarios_for_test_type(test_type: str) -> list:
    """Get all scenarios for a specific test type"""
    test_type_lower = test_type.lower()
    if test_type_lower == "smoke":
        return SMOKE_SCENARIOS
    elif test_type_lower == "integration":
        return INTEGRATION_SCENARIOS
    elif test_type_lower == "sanity":
        return SANITY_SCENARIOS
    else:
        raise ValueError(f"Unknown test type: {test_type}")


def get_scenarios_for_environment_and_types(env: str, test_types: list) -> list:
    """Get scenarios for specific environment and test types"""
    env_scenarios = get_scenarios_for_environment(env)
    filtered_scenarios = []

    for scenario in env_scenarios:
        # Check if any of the requested test types match this scenario's test types
        if any(tt.lower() in scenario.test_types for tt in test_types):
            filtered_scenarios.append(scenario)

    return filtered_scenarios
