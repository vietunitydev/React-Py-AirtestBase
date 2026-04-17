"""Shared utility functions dùng chung trong toàn bộ runner package."""
import os
import time


def device_id_from_uri(device_uri: str) -> str:
    """Trích xuất device ID từ URI. Ví dụ: 192.168.99.71:44087 → 192.168.99.71_44087"""
    return device_uri.split("/")[-1].replace(":", "_")


def test_name_from_file(test_file: str) -> str:
    """Trích xuất tên test từ file path. Ví dụ: tests/test_login.py → test_login"""
    return os.path.basename(test_file).replace(".py", "")


def build_run_key(device_uri: str, test_file: str, attempt: int) -> str:
    """Tạo unique key cho mỗi lần chạy test (device + script + attempt + timestamp)."""
    return f"{device_uri}|{test_file}|{attempt}|{time.time_ns()}"
