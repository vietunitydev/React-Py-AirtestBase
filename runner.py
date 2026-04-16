import os
import time
import datetime
import logging
import threading
import subprocess
import queue
import sys
from html import escape
from collections import deque
from airtest.report.report import simple_report
from configs.settings import (
    LOG_DIR,
    REPORT_DIR,
    DEVICE_URIS,
    TEST_SCRIPTS,
    DEVICE_QUEUE_POLL_INTERVAL_SECONDS,
    MAX_TEST_DURATION,
    MAX_RETRIES,
)

# ---------------------------------------------------------------------------
# Logger
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)

RUNNER_ROOT = os.path.dirname(os.path.abspath(__file__))


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _device_id_from_uri(device_uri: str) -> str:
    """Trích xuất device ID từ URI (dùng chung ở nhiều chỗ)."""
    return device_uri.split("/")[-1].replace(":", "_")


def _test_name_from_file(test_file: str) -> str:
    """Trích xuất tên test từ file path."""
    return os.path.basename(test_file).replace(".py", "")


def ensure_root_dirs() -> None:
    """Đảm bảo thư mục log/report gốc tồn tại."""
    os.makedirs(LOG_DIR, exist_ok=True)
    os.makedirs(REPORT_DIR, exist_ok=True)


def build_run_key(device_uri: str, test_file: str, attempt: int) -> str:
    return f"{device_uri}|{test_file}|{attempt}|{time.time_ns()}"


def detect_non_retryable_error(stdout: str, stderr: str) -> bool:
    """Trả về True nếu là lỗi cấu hình/setup dứt khoát, retry không giải quyết được."""
    combined = f"{stdout}\n{stderr}"
    non_retryable_patterns = [
        "NON_RETRYABLE:",
        "No activities found to run",
        "AIRTEST_DEVICE_URI is required",
        "ModuleNotFoundError",
    ]
    return any(pattern in combined for pattern in non_retryable_patterns)


def trim_error_text(text: str, limit: int = 1200) -> str:
    text = (text or "").strip()
    return text if len(text) <= limit else text[-limit:]


# ---------------------------------------------------------------------------
# Worker
# ---------------------------------------------------------------------------

def run_test_on_device(device_uri, test_file, run_id, date_str, attempt, run_key, result_queue):
    """Worker function chạy một script trên một device cụ thể."""
    script_path = os.path.join(RUNNER_ROOT, test_file)
    device_id = _device_id_from_uri(device_uri)
    test_name = _test_name_from_file(test_file)
    current_log_dir = os.path.join(LOG_DIR, date_str, run_id, device_id, test_name)
    current_report_dir = os.path.join(REPORT_DIR, date_str, run_id, device_id)
    report_file = os.path.join(current_report_dir, f"{test_name}.html")
    log_file = os.path.join(current_log_dir, "log.txt")
    start_ts = time.time()

    status = "FAIL"
    error_message = ""
    return_code = None
    non_retryable = False

    try:
        os.makedirs(current_log_dir, exist_ok=True)
        os.makedirs(current_report_dir, exist_ok=True)

        env = os.environ.copy()
        env["AIRTEST_DEVICE_URI"] = device_uri
        env["AIRTEST_LOG_DIR"] = current_log_dir

        logger.info("[%s] Start test: %s (attempt %d)", device_id, test_name, attempt)

        completed = subprocess.run(
            [sys.executable, script_path],
            env=env,
            capture_output=True,
            text=True,
            check=False,
            timeout=MAX_TEST_DURATION,
            cwd=RUNNER_ROOT,
        )
        return_code = completed.returncode

        if completed.stdout:
            logger.info("[%s] stdout (%s, attempt %d):\n%s", device_id, test_name, attempt, completed.stdout)
        if completed.stderr:
            logger.warning("[%s] stderr (%s, attempt %d):\n%s", device_id, test_name, attempt, completed.stderr)

        if return_code != 0:
            error_message = f"Test process exited with code {return_code}"
            non_retryable = detect_non_retryable_error(completed.stdout, completed.stderr)
            stderr_tail = trim_error_text(completed.stderr)
            if stderr_tail:
                error_message = f"{error_message}. stderr: {stderr_tail}"

        if os.path.exists(log_file):
            simple_report(script_path, logpath=current_log_dir, output=report_file)
            status = "PASS" if return_code == 0 else "FAIL"
            logger.info("[%s] Report generated: %s", device_id, report_file)
        else:
            status = "FAIL"
            missing_msg = f"Missing log file at {log_file}"
            error_message = f"{error_message}; {missing_msg}" if error_message else missing_msg
            logger.error("[%s] %s", device_id, missing_msg)

    except subprocess.TimeoutExpired:
        status = "FAIL"
        error_message = f"Test process exceeded {MAX_TEST_DURATION}s timeout"
        logger.error("[%s] Timeout while running %s", device_id, test_name)

    except Exception as e:
        status = "FAIL"
        error_message = str(e)
        logger.exception("[%s] Exception while running %s: %s", device_id, test_name, e)

    finally:
        duration_seconds = round(time.time() - start_ts, 2)
        result_queue.put(
            {
                "run_key": run_key,
                "device_uri": device_uri,
                "device_id": device_id,
                "test_file": test_file,
                "test_name": test_name,
                "attempt": attempt,
                "status": status,
                "return_code": return_code,
                "log_dir": current_log_dir,
                "report_file": report_file,
                "error": error_message,
                "duration_seconds": duration_seconds,
                "timed_out": False,
                "non_retryable": non_retryable,
            }
        )


# ---------------------------------------------------------------------------
# Watchdog
# ---------------------------------------------------------------------------

def watch_thread_timeout(worker_thread, run_key, timeout_queue):
    """Monitor worker thread và flag timeout mà không block scheduler loop."""
    worker_thread.join(timeout=MAX_TEST_DURATION)
    if worker_thread.is_alive():
        timeout_queue.put(run_key)


# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------

def _build_final_rows(results: list) -> list[str]:
    """Xây dựng các HTML row cho bảng Final Status Per Test."""
    final_by_test: dict = {}
    for item in results:
        key = item["test_file"]
        previous = final_by_test.get(key)
        if not previous or item["attempt"] >= previous["attempt"]:
            final_by_test[key] = item

    rows = []
    for test_file in sorted(final_by_test.keys()):
        item = final_by_test[test_file]
        rows.append(
            "<tr>"
            f"<td>{escape(item['test_name'])}</td>"
            f"<td>{escape(item['device_id'])}</td>"
            f"<td>{item['attempt']}</td>"
            f"<td>{escape(item['status'])}</td>"
            f"<td>{escape(item['error'] or '')}</td>"
            "</tr>"
        )
    return rows


def _build_detail_rows(results: list, run_report_dir: str) -> list[str]:
    """Xây dựng các HTML row cho bảng All Attempts."""
    rows = []
    for item in results:
        rel_report = os.path.relpath(item["report_file"], start=run_report_dir)
        report_link = (
            f'<a href="{escape(rel_report)}">Open report</a>'
            if os.path.exists(item["report_file"])
            else "N/A"
        )
        rows.append(
            "<tr>"
            f"<td>{escape(item['device_id'])}</td>"
            f"<td>{escape(item['test_name'])}</td>"
            f"<td>{item['attempt']}</td>"
            f"<td>{escape(item['status'])}</td>"
            f"<td>{item['return_code'] if item['return_code'] is not None else 'N/A'}</td>"
            f"<td>{item['duration_seconds']}</td>"
            f"<td>{escape(item['error'] or '')}</td>"
            f"<td>{report_link}</td>"
            "</tr>"
        )
    return rows


def build_summary_report(results: list, date_str: str, run_id: str) -> str:
    """Tạo summary HTML report với link đến từng test report."""
    run_report_dir = os.path.join(REPORT_DIR, date_str, run_id)
    os.makedirs(run_report_dir, exist_ok=True)
    summary_file = os.path.join(run_report_dir, "summary.html")

    final_rows = _build_final_rows(results)
    detail_rows = _build_detail_rows(results, run_report_dir)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>Airtest Summary - {escape(run_id)}</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; margin: 24px; }}
    h1, h2 {{ margin-bottom: 8px; }}
    table {{ border-collapse: collapse; width: 100%; margin-bottom: 24px; }}
    th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
    th {{ background: #f5f5f5; }}
    tr:nth-child(even) {{ background: #fafafa; }}
  </style>
</head>
<body>
  <h1>Run Summary</h1>
  <p>Date: {escape(date_str)} | Run ID: {escape(run_id)}</p>
  <h2>Final Status Per Test</h2>
  <table>
    <thead>
      <tr>
        <th>Test</th>
        <th>Device</th>
        <th>Attempt</th>
        <th>Status</th>
        <th>Error</th>
      </tr>
    </thead>
    <tbody>
      {''.join(final_rows)}
    </tbody>
  </table>
  <h2>All Attempts</h2>
  <table>
    <thead>
      <tr>
        <th>Device</th>
        <th>Test</th>
        <th>Attempt</th>
        <th>Status</th>
        <th>Return Code</th>
        <th>Duration (s)</th>
        <th>Error</th>
        <th>Report</th>
      </tr>
    </thead>
    <tbody>
      {''.join(detail_rows)}
    </tbody>
  </table>
</body>
</html>
"""

    with open(summary_file, "w", encoding="utf-8") as f:
        f.write(html)

    return summary_file


# ---------------------------------------------------------------------------
# Retry / failure helpers
# ---------------------------------------------------------------------------

def queue_retry_if_needed(result: dict, test_queue: deque) -> None:
    if result["status"] == "PASS":
        return

    if result.get("non_retryable"):
        logger.warning(
            "[%s] Retry skipped for %s — failure is non-retryable.",
            result["device_id"],
            result["test_name"],
        )
        return

    if result["attempt"] <= MAX_RETRIES:
        next_attempt = result["attempt"] + 1
        test_queue.append({"test_file": result["test_file"], "attempt": next_attempt})
        logger.info(
            "[%s] Retry scheduled for %s (attempt %d/%d)",
            result["device_id"],
            result["test_name"],
            next_attempt,
            MAX_RETRIES + 1,
        )


def mark_remaining_as_failed(test_queue: deque, results: list) -> None:
    while test_queue:
        pending = test_queue.popleft()
        test_name = _test_name_from_file(pending["test_file"])
        results.append(
            {
                "run_key": "N/A",
                "device_uri": "N/A",
                "device_id": "N/A",
                "test_file": pending["test_file"],
                "test_name": test_name,
                "attempt": pending["attempt"],
                "status": "FAIL",
                "return_code": None,
                "log_dir": "N/A",
                "report_file": os.path.join(REPORT_DIR, "N/A", "N/A", "N/A"),
                "error": "No available device to continue execution.",
                "duration_seconds": 0,
                "timed_out": False,
                "non_retryable": True,
            }
        )


# ---------------------------------------------------------------------------
# Main scheduler
# ---------------------------------------------------------------------------

def run_all_tests() -> None:
    ensure_root_dirs()
    date_str = datetime.datetime.now().strftime("%Y-%m-%d")
    run_id = datetime.datetime.now().strftime("%H-%M-%S")

    device_queue = deque(DEVICE_URIS)
    test_queue = deque({"test_file": script, "attempt": 1} for script in TEST_SCRIPTS)
    active_threads: dict = {}
    timed_out_devices: set = set()
    result_queue: queue.Queue = queue.Queue()
    timeout_queue: queue.Queue = queue.Queue()
    results: list = []

    logger.info("Run started: %s | devices=%d | scripts=%d", run_id, len(DEVICE_URIS), len(TEST_SCRIPTS))

    while test_queue or active_threads:
        # --- Xử lý timeout ---
        while not timeout_queue.empty():
            timed_out_run_key = timeout_queue.get()
            active = active_threads.pop(timed_out_run_key, None)
            if not active:
                continue

            timed_out_devices.add(active["device_uri"])

            timeout_result = {
                "run_key": timed_out_run_key,
                "device_uri": active["device_uri"],
                "device_id": active["device_id"],
                "test_file": active["test_file"],
                "test_name": active["test_name"],
                "attempt": active["attempt"],
                "status": "FAIL",
                "return_code": None,
                "log_dir": os.path.join(LOG_DIR, date_str, run_id, active["device_id"], active["test_name"]),
                "report_file": os.path.join(REPORT_DIR, date_str, run_id, active["device_id"], f"{active['test_name']}.html"),
                "error": f"Timed out after {MAX_TEST_DURATION}s",
                "duration_seconds": MAX_TEST_DURATION,
                "timed_out": True,
                "non_retryable": False,
            }
            results.append(timeout_result)
            queue_retry_if_needed(timeout_result, test_queue)
            logger.warning("[%s] Marked as timed out and removed from available pool.", active["device_id"])

        # --- Thu thập kết quả worker đã xong ---
        while not result_queue.empty():
            result = result_queue.get()
            active = active_threads.pop(result["run_key"], None)

            if active and result["device_uri"] not in timed_out_devices:
                device_queue.append(result["device_uri"])

            if any(
                existing["run_key"] == result["run_key"] and existing.get("timed_out")
                for existing in results
            ):
                continue

            results.append(result)
            queue_retry_if_needed(result, test_queue)

        # --- Không còn device để chạy ---
        if test_queue and not device_queue and not active_threads:
            logger.warning("No available device remains to continue queued tests.")
            mark_remaining_as_failed(test_queue, results)
            break

        # --- Khởi động worker mới ---
        while test_queue and device_queue:
            next_task = test_queue.popleft()
            current_test = next_task["test_file"]
            current_attempt = next_task["attempt"]
            current_device = device_queue.popleft()
            run_key = build_run_key(current_device, current_test, current_attempt)

            device_id = _device_id_from_uri(current_device)
            test_name = _test_name_from_file(current_test)

            worker = threading.Thread(
                target=run_test_on_device,
                args=(current_device, current_test, run_id, date_str, current_attempt, run_key, result_queue),
                daemon=True,
            )

            active_threads[run_key] = {
                "thread": worker,
                "device_uri": current_device,
                "device_id": device_id,
                "test_file": current_test,
                "test_name": test_name,
                "attempt": current_attempt,
            }

            worker.start()

            watchdog = threading.Thread(
                target=watch_thread_timeout,
                args=(worker, run_key, timeout_queue),
                daemon=True,
            )
            watchdog.start()

        time.sleep(DEVICE_QUEUE_POLL_INTERVAL_SECONDS)

    summary_file = build_summary_report(results, date_str, run_id)
    logger.info("Run completed: %s", run_id)
    logger.info("Summary report: %s", summary_file)


if __name__ == "__main__":
    run_all_tests()