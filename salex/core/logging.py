# salex/core/logging.py
"""
Basic logging configuration.
"""

import logging
import sys

from .config import settings


def configure_logging() -> None:
    """
    Configure root logger for the application.

    TODO:
        - Consider using JSON logging in production.
        - Add per-module loggers if needed.
    """
    log_level = getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)

    logging.basicConfig(
        level=log_level,
        format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)],
    )