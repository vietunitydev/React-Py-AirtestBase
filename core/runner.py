"""Root entry point — delegates to runner package.

How to run:
    python runner.py                          # standard: all tests, distributed
    python runner.py --mode pipeline --pipelines pipe_123,pipe_456
"""
import argparse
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


def parse_args():
    parser = argparse.ArgumentParser(description="AirtestBase test runner")
    parser.add_argument("--mode", default="all", choices=["all", "pipeline"],
                        help="Run mode: 'all' (default) or 'pipeline'")
    parser.add_argument("--pipelines", default="",
                        help="Comma-separated pipeline IDs (only for --mode pipeline)")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    scheduler = TestScheduler()

    if args.mode == "pipeline" and args.pipelines:
        pipeline_ids = [p.strip() for p in args.pipelines.split(",") if p.strip()]
        scheduler.run_pipelines(pipeline_ids)
    else:
        scheduler.run()