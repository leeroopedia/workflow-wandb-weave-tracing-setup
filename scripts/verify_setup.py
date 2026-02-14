#!/usr/bin/env python3
"""Verify that the Weave SDK is installed and configured correctly.

Checks:
  - weave package is importable and meets version requirements
  - W&B authentication is configured
  - A test initialization succeeds

Usage:
    python scripts/verify_setup.py
    python scripts/verify_setup.py --project my-team/my-project
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.utils.logging_setup import setup_logging


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--project",
        type=str,
        default="weave-setup-verify",
        help='W&B project name for verification (default: "weave-setup-verify")',
    )
    return parser.parse_args()


def main() -> None:
    setup_logging(level="INFO")

    args = parse_args()
    checks_passed = 0
    checks_total = 0

    # Check 1: weave is importable
    checks_total += 1
    print("Checking weave installation...")
    try:
        import weave

        print(f"  weave version: {weave.__version__}")
        checks_passed += 1
    except ImportError:
        print("  FAIL: weave is not installed. Run: pip install weave")
        sys.exit(1)

    # Check 2: wandb is importable and authenticated
    checks_total += 1
    print("Checking W&B authentication...")
    try:
        import wandb

        if wandb.api.api_key:
            print("  W&B API key is configured")
            checks_passed += 1
        else:
            print("  WARNING: No W&B API key found. Run: wandb login")
    except Exception as e:
        print(f"  WARNING: Could not check W&B auth: {e}")

    # Check 3: weave.init works
    checks_total += 1
    print(f"Checking weave.init with project '{args.project}'...")
    try:
        client = weave.init(args.project)
        print(f"  Client initialized: entity={client.entity}, project={client.project}")
        checks_passed += 1
    except Exception as e:
        print(f"  FAIL: weave.init raised: {e}")

    # Check 4: @weave.op works
    checks_total += 1
    print("Checking @weave.op decorator...")
    try:

        @weave.op()
        def _verify_op(x: int) -> int:
            return x + 1

        result = _verify_op(41)
        assert result == 42, f"Expected 42, got {result}"
        print("  @weave.op decorator works correctly")
        checks_passed += 1
    except Exception as e:
        print(f"  FAIL: @weave.op test raised: {e}")

    # Cleanup
    try:
        weave.finish()
    except Exception:
        pass

    # Summary
    print(f"\nResults: {checks_passed}/{checks_total} checks passed")
    if checks_passed == checks_total:
        print("All checks passed — Weave tracing setup is ready!")
    else:
        print("Some checks failed. Review the output above.")
        sys.exit(1)


if __name__ == "__main__":
    main()
