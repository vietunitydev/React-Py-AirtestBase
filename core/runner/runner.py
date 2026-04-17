"""Entry point của runner package."""
import logging

from core.runner.scheduler import TestScheduler

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)

if __name__ == "__main__":
    TestScheduler().run()
