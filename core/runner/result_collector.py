"""Result Collector: xử lý result_queue, retry logic, mark failed."""
import logging
import os
from collections import deque

from core.configs.settings import MAX_RETRIES, REPORT_DIR
from core.runner.utils import test_name_from_file

logger = logging.getLogger(__name__)


def queue_retry_if_needed(result: dict, test_queue: deque) -> None:
    """Nếu test fail và còn retry budget → thêm lần thử tiếp vào test_queue."""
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
    """Drain test_queue và đánh dấu tất cả pending tests là FAIL (không còn device)."""
    while test_queue:
        pending = test_queue.popleft()
        test_name = test_name_from_file(pending["test_file"])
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
