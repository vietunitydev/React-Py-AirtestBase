"""Scheduler: Main orchestrator — manages the while loop, device_queue, and test_queue."""
import datetime
import logging
import os
import queue
import re
import subprocess
import threading
import time
from collections import deque

from core.configs.settings import (
    DEVICE_URIS,
    DEVICE_QUEUE_POLL_INTERVAL_SECONDS,
    LOG_DIR,
    MAX_TEST_DURATION,
    REPORT_DIR,
    TEST_SCRIPTS,
    _extract_adb_target,
)
from core.runner.result_collector import mark_remaining_as_failed, queue_retry_if_needed
from core.runner.reporter import build_summary_report
from core.runner.utils import build_run_key, device_id_from_uri, test_name_from_file
from core.runner.watchdog import watch_thread_timeout
from core.runner.worker import run_test_on_device

logger = logging.getLogger(__name__)

_IP_PORT_RE = re.compile(r"^\d{1,3}(?:\.\d{1,3}){3}:\d+$")


def _adb_path() -> str:
    """Return path to adb binary."""
    import os, sys
    adb = os.environ.get("ADB_PATH", "")
    if not adb:
        mac_adb = os.path.expanduser("~/Library/Android/sdk/platform-tools/adb")
        adb = mac_adb if os.path.exists(mac_adb) else "adb"
    return adb


def adb_preflight(device_uris: list) -> None:
    """Run 'adb connect IP:PORT' for wireless devices so ADB can reach them."""
    adb = _adb_path()
    for uri in device_uris:
        target = _extract_adb_target(uri)  # e.g. 10.20.21.204:46731 or RFCTA13VXXT
        if _IP_PORT_RE.match(target):
            try:
                result = subprocess.run(
                    [adb, "connect", target],
                    capture_output=True, text=True, timeout=10
                )
                output = (result.stdout + result.stderr).strip()
                logger.info("[ADB] connect %s → %s", target, output)
            except Exception as e:
                logger.warning("[ADB] connect %s failed: %s", target, e)
        else:
            logger.info("[ADB] USB device %s — skipping connect.", target)


def _ensure_root_dirs() -> None:
    os.makedirs(LOG_DIR, exist_ok=True)
    os.makedirs(REPORT_DIR, exist_ok=True)


class TestScheduler:
    """Main Orchestrator: retrieves tests from queue, assigns to device, collects results, and retries if needed."""

    def run(self) -> None:
        _ensure_root_dirs()
        # Reconnect WiFi-ADB devices before dispatching tests
        adb_preflight(DEVICE_URIS)
        date_str = datetime.datetime.now().strftime("%Y-%m-%d")
        run_id = datetime.datetime.now().strftime("%H-%M-%S")

        device_queue: deque = deque(DEVICE_URIS)
        test_queue: deque = deque({"test_file": script, "attempt": 1} for script in TEST_SCRIPTS)
        active_threads: dict = {}
        timed_out_devices: set = set()
        result_queue: queue.Queue = queue.Queue()
        timeout_queue: queue.Queue = queue.Queue()
        results: list = []

        logger.info(
            "Run started: %s | devices=%d | scripts=%d",
            run_id,
            len(DEVICE_URIS),
            len(TEST_SCRIPTS),
        )

        while test_queue or active_threads:
            self._drain_timeout_queue(
                timeout_queue, active_threads, timed_out_devices,
                test_queue, results, date_str, run_id,
            )
            self._drain_result_queue(
                result_queue, active_threads, timed_out_devices,
                device_queue, test_queue, results,
            )

            if test_queue and not device_queue and not active_threads:
                logger.warning("No available device remains to continue queued tests.")
                mark_remaining_as_failed(test_queue, results)
                break

            self._start_workers(
                test_queue, device_queue, active_threads,
                result_queue, timeout_queue, run_id, date_str,
            )

            time.sleep(DEVICE_QUEUE_POLL_INTERVAL_SECONDS)

        summary_file = build_summary_report(results, date_str, run_id)
        logger.info("Run completed: %s", run_id)
        logger.info("Summary report: %s", summary_file)

    # ------------------------------------------------------------------
    # Private loop helpers
    # ------------------------------------------------------------------

    def _drain_timeout_queue(
        self, timeout_queue, active_threads, timed_out_devices,
        test_queue, results, date_str, run_id,
    ) -> None:
        """Handle all timed-out run_keys from the timeout_queue."""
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
                "report_file": os.path.join(
                    REPORT_DIR, date_str, run_id, active["device_id"],
                    f"{active['test_name']}.html",
                ),
                "error": f"Timed out after {MAX_TEST_DURATION}s",
                "duration_seconds": MAX_TEST_DURATION,
                "timed_out": True,
                "non_retryable": False,
            }
            results.append(timeout_result)
            queue_retry_if_needed(timeout_result, test_queue)
            logger.warning("[%s] Marked as timed out and removed from available pool.", active["device_id"])

    def _drain_result_queue(
        self, result_queue, active_threads, timed_out_devices,
        device_queue, test_queue, results,
    ) -> None:
        """Collect results from finished workers."""
        while not result_queue.empty():
            result = result_queue.get()
            active = active_threads.pop(result["run_key"], None)

            if active and result["device_uri"] not in timed_out_devices:
                device_queue.append(result["device_uri"])

            # Skip if this run_key was already marked as timed out
            if any(
                existing["run_key"] == result["run_key"] and existing.get("timed_out")
                for existing in results
            ):
                continue

            results.append(result)
            queue_retry_if_needed(result, test_queue)

    def _start_workers(
        self, test_queue, device_queue, active_threads,
        result_queue, timeout_queue, run_id, date_str,
    ) -> None:
        """Launch worker + watchdog for each free (test, device) pair."""
        while test_queue and device_queue:
            next_task = test_queue.popleft()
            current_test = next_task["test_file"]
            current_attempt = next_task["attempt"]
            current_device = device_queue.popleft()
            run_key = build_run_key(current_device, current_test, current_attempt)

            device_id = device_id_from_uri(current_device)
            test_name = test_name_from_file(current_test)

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
