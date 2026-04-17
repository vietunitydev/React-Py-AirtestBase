"""Watchdog: monitor worker thread và flag timeout vào timeout_queue."""
import logging

from core.configs.settings import MAX_TEST_DURATION

logger = logging.getLogger(__name__)


def watch_thread_timeout(worker_thread, run_key: str, timeout_queue) -> None:
    """Chờ worker thread kết thúc trong MAX_TEST_DURATION giây.
    Nếu thread vẫn còn sống sau timeout → đẩy run_key vào timeout_queue.
    """
    worker_thread.join(timeout=MAX_TEST_DURATION)
    if worker_thread.is_alive():
        logger.warning("Watchdog: run_key=%s exceeded %ds, flagging as timed out.", run_key, MAX_TEST_DURATION)
        timeout_queue.put(run_key)
