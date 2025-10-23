"""
Enterprise Forensic Investigation System

Advanced autonomous forensic analysis platform for intellectual property theft
and financial fraud investigation.
"""

__version__ = "2.0.0"
__author__ = "Brent Michael Škoda"

from .config import get_config, reload_config
from .utils.logging_config import setup_logging, get_logger
from .utils.metrics import initialize_metrics, get_metrics_collector

__all__ = [
    "get_config",
    "reload_config",
    "setup_logging",
    "get_logger",
    "initialize_metrics",
    "get_metrics_collector",
]
