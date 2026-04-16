import os
import shutil
from airtest.report.report import simple_report
from configs.settings import LOG_DIR, REPORT_DIR

def clean_old_data():
    """Remove old logs and reports before running"""
    for folder in [LOG_DIR, REPORT_DIR]:
        if os.path.exists(folder):
            shutil.rmtree(folder)
        os.makedirs(folder)

def run_all_tests():
    clean_old_data()
    
    # 1. Định nghĩa file test cần chạy
    test_file = "tests/test_login.py"
    
    # 2. Chạy file test thông qua lệnh hệ thống (hoặc import trực tiếp)
    print(f"Đang chạy kịch bản: {test_file}...")
    os.system(f"python3 {test_file}")
    
    # 3. Tạo báo cáo HTML
    report_file = os.path.join(REPORT_DIR, "login_report.html")
    log_file = os.path.join(LOG_DIR, "log.txt")
    if os.path.exists(log_file):
        simple_report(test_file, logpath=LOG_DIR, output=report_file)
        print(f"Hoàn thành! Mở file để xem báo cáo: {report_file}")
    else:
        print(f"Lỗi: Không tìm thấy file {log_file}. Quá trình chạy test có thể đã bị lỗi (crash) từ trước.")

if __name__ == "__main__":
    run_all_tests()