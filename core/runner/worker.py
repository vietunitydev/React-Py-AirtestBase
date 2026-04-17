"""Worker: runs 1 test script on 1 device and returns the result to result_queue."""
import logging
import os
import subprocess
import sys
import time

from airtest.report.report import simple_report

from core.configs.settings import LOG_DIR, REPORT_DIR, MAX_TEST_DURATION, PROJECT_ROOT
from core.runner.utils import device_id_from_uri, test_name_from_file

logger = logging.getLogger(__name__)

# Project root — used as cwd for subprocess and script path resolution
RUNNER_ROOT = PROJECT_ROOT


def detect_non_retryable_error(stdout: str, stderr: str) -> bool:
    """Returns True if it's a definitive configuration/setup error that retry won't fix."""
    combined = f"{stdout}\n{stderr}"
    non_retryable_patterns = [
        "NON_RETRYABLE:",
        "No activities found to run",
        "AIRTEST_DEVICE_URI is required",
        "ModuleNotFoundError",
        # Device offline / not connected — retrying won't help
        "DeviceConnectionError",
        "device not ready",
        "device offline",
        "wait-for-device",
    ]
    return any(pattern in combined for pattern in non_retryable_patterns)


def _trim_error_text(text: str, limit: int = 1200) -> str:
    text = (text or "").strip()
    return text if len(text) <= limit else text[-limit:]


def run_test_on_device(
    device_uri: str,
    test_file: str,
    run_id: str,
    date_str: str,
    attempt: int,
    run_key: str,
    result_queue,
) -> None:
    """Runs test_file on device_uri.
    Responsible for: receiving device + test → executing via subprocess → pushing result into result_queue.
    """
    device_id = device_id_from_uri(device_uri)
    test_name = test_name_from_file(test_file)
    script_path = os.path.join(RUNNER_ROOT, test_file)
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
            stderr_tail = _trim_error_text(completed.stderr)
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
