import json
import logging
import sys
from datetime import datetime

from src.core.config import settings
from src.utils.execution_context import get_execution_context


class JSONFormatter(logging.Formatter):
    """
    Custom JSON formatter for structured logging.
    Includes correlation_id and other execution context IDs.
    """
    def format(self, record):
        context = get_execution_context()

        log_entry = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "level": record.levelname,
            "message": record.getMessage(),
            "component": record.name,
            "environment": settings.ENV,
            "correlation_id": context.get("correlation_id"),
            "pipeline_run_id": context.get("pipeline_run_id"),
            "decision_run_id": context.get("decision_run_id")
        }

        # Add extra fields if present
        if hasattr(record, "extra_fields") and isinstance(record.extra_fields, dict):
            log_entry.update(record.extra_fields)

        # Add exception info if present
        if record.exc_info:
            log_entry["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_entry)

def setup_logger(name: str = "IGTR"):
    """
    Configures and returns a logger with JSON formatting.
    """
    logger = logging.getLogger(name)
    logger.setLevel(settings.LOG_LEVEL)

    # Remove existing handlers to avoid duplicates
    if logger.hasHandlers():
        logger.handlers.clear()

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JSONFormatter())
    logger.addHandler(handler)

    return logger

# Global default logger
logger = setup_logger()
base_logger = logger # Alias
