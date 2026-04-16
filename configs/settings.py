import os

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Định dạng đúng: android://<adb_host>:<adb_server_port>/<device_serial>
# Sử dụng 127.0.0.1:5037 (adb server cục bộ mặc định) để kết nối thiết bị qua wifi
DEVICE_URI = "android://127.0.0.1:5037/10.20.21.185:46207"
LOG_DIR = os.path.join(PROJECT_ROOT, "logs")
REPORT_DIR = os.path.join(PROJECT_ROOT, "reports")

DEFAULT_THRESHOLD = 0.8
TIMEOUT = 20