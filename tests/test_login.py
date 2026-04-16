import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from airtest.core.api import *
from configs.settings import (
    PROJECT_ROOT,
    LOG_DIR,
    TEST_APP_PACKAGE,
    APP_RESTART_WAIT_SECONDS,
)
from pages.loginpage import LoginPage

# Read DEVICE_URI and LOG_DIR from environment variables (injected by runner.py).
active_device = os.environ.get("AIRTEST_DEVICE_URI")
active_log_dir = os.environ.get("AIRTEST_LOG_DIR", LOG_DIR)

if not active_device:
    raise EnvironmentError("AIRTEST_DEVICE_URI is required but was not provided.")

# config settings
auto_setup(__file__, logdir=active_log_dir, devices=[active_device], project_root=PROJECT_ROOT)

def run_test():
    # Isolation principle: reset/start app for each test execution.
    stop_app(TEST_APP_PACKAGE)
    sleep(APP_RESTART_WAIT_SECONDS)
    start_app(TEST_APP_PACKAGE)
    
    log("=== START TEST CASE: LOGIN ===")
    
    # init page
    login_page = LoginPage()
    
    try:
        # execute login flow
        login_page.login()
        
        log("Test Case Pass", snapshot=True)
    except Exception as e:
        log(f"Test Case Fail: {str(e)}", snapshot=True)
        raise

if __name__ == "__main__":
    run_test()