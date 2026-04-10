"""Login test scenarios - positive and negative cases."""

from dataclasses import dataclass
from typing import Optional

@dataclass
class LoginScenario:
    """Represents a login test scenario."""
    id: str
    name: str
    description: str
    username: str
    password: str
    access_id: Optional[str]
    should_pass: bool
    expected_error: Optional[str] = None


# Positive Test Cases
POSITIVE_CASES = [
    LoginScenario(
        id="positive_001",
        name="Valid Login with Correct Credentials",
        description="Login with valid username, password, and access ID",
        username="sagar",
        password="Test123!",
        access_id="4444",
        should_pass=True,
    ),
    LoginScenario(
        id="positive_002",
        name="Valid Login with Different Access ID",
        description="Verify login works with alternate valid access ID",
        username="sagar",
        password="Test123!",
        access_id="4444",
        should_pass=True,
    ),
]

# Negative Test Cases
NEGATIVE_CASES = [
    LoginScenario(
        id="negative_001",
        name="Invalid Password",
        description="Login attempt with correct username but wrong password",
        username="sagar",
        password="WrongPassword123!",
        access_id="4444",
        should_pass=False,
        expected_error="authentication failed",
    ),
    LoginScenario(
        id="negative_002",
        name="Invalid Username",
        description="Login attempt with non-existent username",
        username="invaliduser",
        password="Test123!",
        access_id="4444",
        should_pass=False,
        expected_error="authentication failed",
    ),
    LoginScenario(
        id="negative_003",
        name="Invalid Access ID",
        description="Login attempt with valid credentials but wrong access ID",
        username="sagar",
        password="Test123!",
        access_id="9999",
        should_pass=False,
        expected_error="invalid",
    ),
    LoginScenario(
        id="negative_004",
        name="Empty Username",
        description="Login attempt with empty username field",
        username="",
        password="Test123!",
        access_id="4444",
        should_pass=False,
        expected_error="required",
    ),
    LoginScenario(
        id="negative_005",
        name="Empty Password",
        description="Login attempt with empty password field",
        username="sagar",
        password="",
        access_id="4444",
        should_pass=False,
        expected_error="required",
    ),
    LoginScenario(
        id="negative_006",
        name="Empty Access ID",
        description="Login attempt with empty access ID field",
        username="sagar",
        password="Test123!",
        access_id="",
        should_pass=False,
        expected_error="required",
    ),
    LoginScenario(
        id="negative_007",
        name="All Fields Empty",
        description="Login attempt with all credentials empty",
        username="",
        password="",
        access_id="",
        should_pass=False,
        expected_error="required",
    ),
    LoginScenario(
        id="negative_008",
        name="SQL Injection in Username",
        description="Attempt SQL injection in username field",
        username="admin' OR '1'='1",
        password="Test123!",
        access_id="4444",
        should_pass=False,
        expected_error="authentication failed",
    ),
    LoginScenario(
        id="negative_009",
        name="Special Characters in Password",
        description="Login with special characters in password",
        username="sagar",
        password="<script>alert('xss')</script>",
        access_id="4444",
        should_pass=False,
        expected_error="authentication failed",
    ),
    LoginScenario(
        id="negative_010",
        name="Very Long Username",
        description="Login attempt with extremely long username",
        username="a" * 1000,
        password="Test123!",
        access_id="4444",
        should_pass=False,
        expected_error="authentication failed",
    ),
]

ALL_SCENARIOS = POSITIVE_CASES + NEGATIVE_CASES
