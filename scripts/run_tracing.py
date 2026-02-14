#!/usr/bin/env python3
"""Run the complete Weave tracing workflow.

Executes all six steps of the tracing setup workflow:
  1. (Prerequisites) Ensure weave is installed
  2. Initialize the Weave client
  3. Decorate functions with @weave.op (already done at import time)
  4. Execute traced functions
  5. Optionally publish and retrieve objects
  6. Finalize the session

Usage:
    python scripts/run_tracing.py
    python scripts/run_tracing.py --project my-team/my-project
    python scripts/run_tracing.py --config config/default.yaml
    python scripts/run_tracing.py --help
"""

import argparse
import asyncio
import logging
import sys
from pathlib import Path

# Add project root to path so src is importable
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.utils.config import load_config
from src.utils.logging_setup import setup_logging
from src.tracing.client import initialize_weave, finalize_session
from src.tracing.ops import traced_function, traced_async_function, traced_pipeline
from src.objects.publisher import publish_object, retrieve_object

logger = logging.getLogger(__name__)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--project",
        type=str,
        default=None,
        help='W&B project name, e.g. "my-team/my-project" (overrides config)',
    )
    parser.add_argument(
        "--config",
        type=str,
        default=None,
        help="Path to YAML config file (default: config/default.yaml)",
    )
    parser.add_argument(
        "--sample-rate",
        type=float,
        default=None,
        help="Tracing sample rate 0.0-1.0 (overrides config)",
    )
    parser.add_argument(
        "--publish",
        action="store_true",
        default=False,
        help="Publish results to the Weave backend after tracing",
    )
    parser.add_argument(
        "--log-level",
        type=str,
        default=None,
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Log level (overrides config)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    # Load config
    config = load_config(args.config)

    # Setup logging
    log_level = args.log_level or config.get("logging", {}).get("level", "INFO")
    log_fmt = config.get("logging", {}).get(
        "format", "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )
    setup_logging(level=log_level, fmt=log_fmt)

    # Resolve project name
    project_name = args.project or config.get("project", {}).get("name", "weave-tracing-demo")

    # ── Step 2: Initialize Weave Client ──
    logger.info("Step 2: Initializing Weave client...")
    client = initialize_weave(project_name)
    logger.info("Weave client ready for project: %s", project_name)

    try:
        # ── Step 3 & 4: Execute Traced Functions ──
        # (Step 3 — decoration — happens at import time in src/tracing/ops.py)
        logger.info("Step 4: Executing traced functions...")

        # Run a simple traced function
        result1 = traced_function("hello weave", multiplier=3)
        logger.info("traced_function result: %s", result1)

        # Run an async traced function
        result2 = asyncio.run(traced_async_function(["alpha", "beta", "gamma"]))
        logger.info("traced_async_function result: %s", result2)

        # Run a pipeline that creates nested call trees
        result3 = traced_pipeline("pipeline input")
        logger.info("traced_pipeline result: %s", result3)

        # ── Step 5: Publish and Retrieve Objects ──
        if args.publish:
            logger.info("Step 5: Publishing results...")
            ref = publish_object(
                {"results": [result1, result3], "async_result": result2},
                name="tracing-demo-results",
            )
            logger.info("Published at: %s", ref)

            retrieved = retrieve_object("tracing-demo-results")
            logger.info("Retrieved object: %s", type(retrieved).__name__)

    finally:
        # ── Step 6: Finalize Session ──
        logger.info("Step 6: Finalizing session...")
        finalize_session()

    logger.info("Tracing workflow completed successfully!")


if __name__ == "__main__":
    main()
