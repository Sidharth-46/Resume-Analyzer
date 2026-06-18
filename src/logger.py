"""
Logging utility for the Resume Analyzer ATS system.

Provides a configured logger that writes to both the console and
a persistent log file at logs/training.log. All modules should
use ``get_logger(__name__)`` to obtain their logger instance.
"""

import logging
import os
import sys
from typing import Optional

from config import LOG_FILE, LOG_DIR


_INITIALIZED: bool = False


def get_logger(name: Optional[str] = None) -> logging.Logger:
    """
    Return a configured logger instance.

    On the first call the root logger is configured with a file handler
    (``logs/training.log``) and a console handler. Subsequent calls
    return child loggers that inherit this configuration.

    Args:
        name: Logger name, typically ``__name__`` of the calling module.

    Returns:
        A ``logging.Logger`` instance.
    """
    global _INITIALIZED

    if not _INITIALIZED:
        _setup_root_logger()
        _INITIALIZED = True

    return logging.getLogger(name or "resume_analyzer")


def _setup_root_logger() -> None:
    """Configure the root logger with file and console handlers."""
    os.makedirs(LOG_DIR, exist_ok=True)

    root_logger = logging.getLogger("resume_analyzer")
    root_logger.setLevel(logging.DEBUG)

    # Prevent duplicate handlers on re-import
    if root_logger.handlers:
        return

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # File handler — captures everything (DEBUG and above)
    file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    # Console handler — INFO and above
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)
