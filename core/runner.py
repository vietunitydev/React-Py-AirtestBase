"""Root entry point — delegates to runner package.

How to run:
    python runner.py
"""
import logging
import sys
import os

# Add project root to sys.path to allow core.* imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from core.runner.scheduler import TestScheduler

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)

if __name__ == "__main__":
    TestScheduler().run()