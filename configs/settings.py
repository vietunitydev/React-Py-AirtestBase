import os

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---------------------------------------------------------------------------
# Device configuration
# Định dạng: android://<adb_host>:<adb_server_port>/<device_serial>
# Sử dụng 127.0.0.1:5037 (adb server cục bộ mặc định) để kết nối qua wifi
# ---------------------------------------------------------------------------
DEVICE_URIS = [
    "android://127.0.0.1:5037/192.168.99.71:44087",
    "android://127.0.0.1:5037/192.168.99.74:44607",
]

# ---------------------------------------------------------------------------
# Test scripts — mỗi entry là path tương đối từ project root
# ---------------------------------------------------------------------------
TEST_SCRIPTS = [
    "tests/test_login.py",
    # "tests/test_registration.py",
    # "tests/test_profile_update.py",
]

# ---------------------------------------------------------------------------
# App under test
# ---------------------------------------------------------------------------
TEST_APP_PACKAGE = "com.aiavatar.nemrecall"
TEST_APP_ACTIVITY = None

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
LOG_DIR = os.path.join(PROJECT_ROOT, "logs")
REPORT_DIR = os.path.join(PROJECT_ROOT, "reports")

# ---------------------------------------------------------------------------
# Image matching
# ---------------------------------------------------------------------------
DEFAULT_THRESHOLD = 0.8
TIMEOUT = 20

# ---------------------------------------------------------------------------
# Scheduler and execution controls
# ---------------------------------------------------------------------------
DEVICE_QUEUE_POLL_INTERVAL_SECONDS = 2
MAX_TEST_DURATION = 900
MAX_RETRIES = 2

# ---------------------------------------------------------------------------
# App isolation between test scripts
# ---------------------------------------------------------------------------
APP_RESTART_WAIT_SECONDS = 2

# ---------------------------------------------------------------------------
# Shared UI interaction constants
# ---------------------------------------------------------------------------
CLEAR_TEXT_KEYEVENT_COUNT = 15
CLEAR_INPUT_PRE_TYPE_DELAY_SECONDS = 0.5