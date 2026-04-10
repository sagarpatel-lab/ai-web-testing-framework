#!/usr/bin/env python
"""Quick test runner script"""

import asyncio
from tests.people_tasks_tests import run_people_tasks_tests

if __name__ == "__main__":
    asyncio.run(run_people_tasks_tests(test_type="comprehensive", environment="opssite", generate_report=True))
