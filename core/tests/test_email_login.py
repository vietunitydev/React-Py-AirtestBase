# 📋 AUTO-GENERATED from: specs/email_login_spec.md
# Status: VERIFIED by tester
# ---------------------------------------------------------------------------
import os
import sys

# Ensure project root is in path for core.* imports
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from airtest.core.api import auto_setup, stop_app, start_app, log
from airtest.core.error import AirtestError
from core.configs.settings import (
    PROJECT_ROOT,
    LOG_DIR,
    TEST_APP_PACKAGE,
    TEST_APP_ACTIVITY,
    APP_RESTART_WAIT_SECONDS,
)
from core.pages.emailloginpage import EmailLoginPage

# ---------------------------------------------------------------------------
# ⚙️  Test credentials — thay bằng tài khoản test thực tế
# ---------------------------------------------------------------------------
TEST_EMAIL = "vietunitydev2222@gmail.com"        # TODO: thay bằng email tài khoản test
TEST_PASSWORD = "Doanquocviet2006"          # TODO: thay bằng mật khẩu tài khoản test

# ---------------------------------------------------------------------------
# Device & log dir được inject bởi runner.py qua environment variables
# ---------------------------------------------------------------------------
active_device = os.environ.get("AIRTEST_DEVICE_URI")
active_log_dir = os.environ.get("AIRTEST_LOG_DIR", LOG_DIR)

if not active_device:
    raise EnvironmentError("NON_RETRYABLE: AIRTEST_DEVICE_URI is required but was not provided.")

auto_setup(__file__, logdir=active_log_dir, devices=[active_device], project_root=PROJECT_ROOT)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _reset_and_launch_app() -> None:
    """Dừng và khởi động lại app để đảm bảo isolation giữa các test."""
    from airtest.core.api import sleep
    stop_app(TEST_APP_PACKAGE)
    sleep(APP_RESTART_WAIT_SECONDS)
    try:
        if TEST_APP_ACTIVITY:
            start_app(TEST_APP_PACKAGE, TEST_APP_ACTIVITY)
        else:
            start_app(TEST_APP_PACKAGE)
    except AirtestError as exc:
        msg = str(exc)
        if "No activities found to run" in msg:
            raise RuntimeError(
                "NON_RETRYABLE: Invalid app launch config. "
                f"Package '{TEST_APP_PACKAGE}' and activity '{TEST_APP_ACTIVITY}' "
                "cannot be launched on this device."
            ) from exc
        raise


# ---------------------------------------------------------------------------
# Test entry point
# ---------------------------------------------------------------------------

def run_test() -> None:
    """Isolation: reset/start app → chạy full email login flow."""
    _reset_and_launch_app()

    log("=== START TEST CASE: EMAIL LOGIN ===")
    email_login_page = EmailLoginPage()

    try:
        email_login_page.login(
            email=TEST_EMAIL,
            password=TEST_PASSWORD,
        )
        log("Test Case Pass", snapshot=True)
    except AssertionError as e:
        log(f"Test Case Fail (Assertion): {str(e)}", snapshot=True)
        raise
    except Exception as e:
        log(f"Test Case Fail: {str(e)}", snapshot=True)
        raise


if __name__ == "__main__":
    run_test()
