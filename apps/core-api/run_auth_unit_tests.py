import sys
import os
import asyncio

# Ensure proper event loop on Windows
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

sys.path.insert(0, os.path.abspath("."))
sys.path.insert(0, os.path.abspath("../../libs/observability"))

import pytest

if __name__ == "__main__":
    exit_code = pytest.main([
        "tests/unit/application/test_register_use_case.py",
        "tests/unit/application/test_login_use_case.py",
        "tests/unit/application/test_logout_use_case.py",
        "tests/unit/application/test_refresh_token_use_case.py",
        "tests/unit/application/test_reset_password_use_case.py",
        "tests/unit/application/test_verify_email_use_case.py",
        "tests/unit/application/test_list_login_history_use_case.py",
        "-v",
        "-s",
        "-o", "asyncio_mode=auto"
    ])
    sys.exit(exit_code)

