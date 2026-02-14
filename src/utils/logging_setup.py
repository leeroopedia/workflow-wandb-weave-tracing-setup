"""Logging configuration.

Sets up structured logging for the tracing workflow.
"""

import logging
import sys


def setup_logging(
    level: str = "INFO",
    fmt: str = "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
) -> None:
    """Configure logging for the application.

    Args:
        level: Log level string (DEBUG, INFO, WARNING, ERROR).
        fmt: Log format string.
    """
    numeric_level = getattr(logging, level.upper(), logging.INFO)
    logging.basicConfig(
        level=numeric_level,
        format=fmt,
        stream=sys.stdout,
        force=True,
    )
