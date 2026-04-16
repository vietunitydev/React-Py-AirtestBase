import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from airtest.core.api import *
from configs.settings import DEVICE_URI, PROJECT_ROOT, LOG_DIR
from pages.loginpage import LoginPage

# config settings
auto_setup(__file__, logdir=LOG_DIR, devices=[DEVICE_URI], project_root=PROJECT_ROOT)

def run_test():
    log("=== BẮT ĐẦU TEST CASE: ĐĂNG NHẬP ===")
    
    # init page
    login_page = LoginPage()
    
    try:
        # execute login flow
        login_page.login()
        
        log("Test Case Pass", snapshot=True)
    except Exception as e:
        log(f"Test Case Fail: {str(e)}", snapshot=True)
        raise e

if __name__ == "__main__":
    run_test()