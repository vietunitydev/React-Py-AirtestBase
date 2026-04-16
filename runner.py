import os
import time
import datetime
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

RUNNER_ROOT = os.path.dirname(os.path.abspath(__file__))

def ensure_root_dirs():
    """Ensure base log/report directories exist."""
    os.makedirs(LOG_DIR, exist_ok=True)
    os.makedirs(REPORT_DIR, exist_ok=True)


def build_run_key(device_uri, test_file, attempt):
    return f"{device_uri}|{test_file}|{attempt}|{time.time_ns()}"


def detect_non_retryable_error(stdout, stderr):
    """Return True for deterministic configuration/setup errors that retries cannot fix."""
    combined = f"{stdout}\n{stderr}"
    non_retryable_patterns = [
        "NON_RETRYABLE:",
        "No activities found to run",
        "AIRTEST_DEVICE_URI is required",
        "ModuleNotFoundError",
    ]
    return any(pattern in combined for pattern in non_retryable_patterns)


def trim_error_text(text, limit=1200):
    text = (text or "").strip()
    if len(text) <= limit:
        return text
    return text[-limit:]


def run_test_on_device(device_uri, test_file, run_id, date_str, attempt, run_key, result_queue):
    """Worker function to run a script on a specific device."""
    script_path = os.path.join(RUNNER_ROOT, test_file)
    device_id = device_uri.split('/')[-1].replace(':', '_')
    test_name = os.path.basename(test_file).replace('.py', '')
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
        # Prepare directories
        os.makedirs(current_log_dir, exist_ok=True)
        os.makedirs(current_report_dir, exist_ok=True)

        # Pass parameters via environment variables
        env = os.environ.copy()
        env["AIRTEST_DEVICE_URI"] = device_uri
        env["AIRTEST_LOG_DIR"] = current_log_dir

        print(f"[{device_id}] Start test: {test_name} (attempt {attempt})")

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
            print(f"[{device_id}] stdout ({test_name}, attempt {attempt}):\n{completed.stdout}")
        if completed.stderr:
            print(f"[{device_id}] stderr ({test_name}, attempt {attempt}):\n{completed.stderr}")

        if return_code != 0:
            error_message = f"Test process exited with code {return_code}"
            non_retryable = detect_non_retryable_error(completed.stdout, completed.stderr)
            stderr_tail = trim_error_text(completed.stderr)
            if stderr_tail:
                error_message = f"{error_message}. stderr: {stderr_tail}"

        if os.path.exists(log_file):
            simple_report(script_path, logpath=current_log_dir, output=report_file)
            status = "PASS" if return_code == 0 else "FAIL"
            print(f"[{device_id}] Report generated: {report_file}")
        else:
            status = "FAIL"
            if error_message:
                error_message = f"{error_message}; Missing log file at {log_file}"
            else:
                error_message = f"Missing log file at {log_file}"
            print(f"[{device_id}] Error: {error_message}")

    except subprocess.TimeoutExpired:
        status = "FAIL"
        error_message = f"Test process exceeded {MAX_TEST_DURATION}s timeout"
        print(f"[{device_id}] Timeout while running {test_name}")

    except Exception as e:
        status = "FAIL"
        error_message = str(e)
        print(f"[{device_id}] Exception while running {test_name}: {e}")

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


def watch_thread_timeout(worker_thread, run_key, timeout_queue):
    """Monitor a worker thread and flag timeout without blocking scheduler loops."""
    worker_thread.join(timeout=MAX_TEST_DURATION)
    if worker_thread.is_alive():
        timeout_queue.put(run_key)


def build_summary_report(results, date_str, run_id):
    """Generate summary report with links to per-test reports."""
    run_report_dir = os.path.join(REPORT_DIR, date_str, run_id)
    os.makedirs(run_report_dir, exist_ok=True)
    summary_file = os.path.join(run_report_dir, "summary.html")

    final_by_test = {}
    for item in results:
        key = item["test_file"]
        previous = final_by_test.get(key)
        if not previous or item["attempt"] >= previous["attempt"]:
            final_by_test[key] = item

    final_rows = []
    for test_file in sorted(final_by_test.keys()):
        item = final_by_test[test_file]
        final_rows.append(
            "<tr>"
            f"<td>{escape(item['test_name'])}</td>"
            f"<td>{escape(item['device_id'])}</td>"
            f"<td>{item['attempt']}</td>"
            f"<td>{escape(item['status'])}</td>"
            f"<td>{escape(item['error'] or '')}</td>"
            "</tr>"
        )

    detail_rows = []
    for item in results:
        rel_report = os.path.relpath(item["report_file"], start=run_report_dir)
        report_link = (
            f"<a href=\"{escape(rel_report)}\">Open report</a>"
            if os.path.exists(item["report_file"])
            else "N/A"
        )
        detail_rows.append(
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

    html = f"""<!DOCTYPE html>
<html lang=\"en\">
<head>
  <meta charset=\"UTF-8\" />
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


def queue_retry_if_needed(result, test_queue):
    if result["status"] == "PASS":
        return

    if result.get("non_retryable"):
        print(
            f"[{result['device_id']}] Retry skipped for {result['test_name']} "
            "because failure is non-retryable."
        )
        return

    if result["attempt"] <= MAX_RETRIES:
        next_attempt = result["attempt"] + 1
        test_queue.append({"test_file": result["test_file"], "attempt": next_attempt})
        print(
            f"[{result['device_id']}] Retry scheduled for {result['test_name']} "
            f"(attempt {next_attempt}/{MAX_RETRIES + 1})"
        )


def mark_remaining_as_failed(test_queue, results):
    while test_queue:
        pending = test_queue.popleft()
        test_name = os.path.basename(pending["test_file"]).replace('.py', '')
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

def run_all_tests():
    ensure_root_dirs()
    date_str = datetime.datetime.now().strftime("%Y-%m-%d")
    run_id = datetime.datetime.now().strftime("%H-%M-%S")

    # queues
    device_queue = deque(DEVICE_URIS)
    test_queue = deque({"test_file": script, "attempt": 1} for script in TEST_SCRIPTS)
    active_threads = {}
    timed_out_devices = set()
    result_queue = queue.Queue()
    timeout_queue = queue.Queue()
    results = []

    print(f"Run started: {run_id}, devices={len(DEVICE_URIS)}, scripts={len(TEST_SCRIPTS)}")

    while test_queue or active_threads:
        # Process timed-out workers first to avoid blocked device reuse.
        while not timeout_queue.empty():
            timed_out_run_key = timeout_queue.get()
            active = active_threads.pop(timed_out_run_key, None)
            if not active:
                continue

            device_uri = active["device_uri"]
            device_id = active["device_id"]
            test_file = active["test_file"]
            test_name = active["test_name"]
            attempt = active["attempt"]

            timed_out_devices.add(device_uri)

            timeout_result = {
                "run_key": timed_out_run_key,
                "device_uri": device_uri,
                "device_id": device_id,
                "test_file": test_file,
                "test_name": test_name,
                "attempt": attempt,
                "status": "FAIL",
                "return_code": None,
                "log_dir": os.path.join(LOG_DIR, date_str, run_id, device_id, test_name),
                "report_file": os.path.join(REPORT_DIR, date_str, run_id, device_id, f"{test_name}.html"),
                "error": f"Timed out after {MAX_TEST_DURATION}s",
                "duration_seconds": MAX_TEST_DURATION,
                "timed_out": True,
                "non_retryable": False,
            }
            results.append(timeout_result)
            queue_retry_if_needed(timeout_result, test_queue)
            print(f"[{device_id}] Marked as timed out and removed from available pool.")

        # Collect finished worker results.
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

        # If there are pending tests but no way to run them, terminate gracefully.
        if test_queue and not device_queue and not active_threads:
            print("No available device remains to continue queued tests.")
            mark_remaining_as_failed(test_queue, results)
            break

        # Start new workers when both test and device are available.
        while test_queue and device_queue:
            next_task = test_queue.popleft()
            current_test = next_task["test_file"]
            current_attempt = next_task["attempt"]
            current_device = device_queue.popleft()
            run_key = build_run_key(current_device, current_test, current_attempt)

            worker = threading.Thread(
                target=run_test_on_device,
                args=(
                    current_device,
                    current_test,
                    run_id,
                    date_str,
                    current_attempt,
                    run_key,
                    result_queue,
                ),
                daemon=True,
            )

            device_id = current_device.split('/')[-1].replace(':', '_')
            test_name = os.path.basename(current_test).replace('.py', '')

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
    print(f"Run completed: {run_id}")
    print(f"Summary report: {summary_file}")

if __name__ == "__main__":
    run_all_tests()