import os
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
import json
import logging
from io import StringIO

from src.utils.execution_context import clear_execution_context, set_execution_context
from src.utils.logger import JSONFormatter


def test_logger_json_format():
    """Verify that the logger outputs valid JSON with expected fields."""
    log_output = StringIO()
    logger = logging.getLogger("test_json")
    logger.setLevel(logging.INFO)

    handler = logging.StreamHandler(log_output)
    handler.setFormatter(JSONFormatter())
    logger.addHandler(handler)

    set_execution_context(correlation_id="test-corr-id", pipeline_run_id=123)

    logger.info("Test message")

    output = log_output.getvalue().strip()
    log_data = json.loads(output)

    assert log_data["message"] == "Test message"
    assert log_data["level"] == "INFO"
    assert log_data["correlation_id"] == "test-corr-id"
    assert log_data["pipeline_run_id"] == 123
    assert "timestamp" in log_data

    clear_execution_context()

def test_logger_extra_fields():
    """Verify that extra fields are included in the JSON output."""
    log_output = StringIO()
    logger = logging.getLogger("test_extra")
    logger.setLevel(logging.INFO)

    handler = logging.StreamHandler(log_output)
    handler.setFormatter(JSONFormatter())
    logger.addHandler(handler)

    logger.info("Message with extra", extra={"extra_fields": {"user_id": 1, "action": "test"}})

    output = log_output.getvalue().strip()
    log_data = json.loads(output)

    assert log_data["user_id"] == 1
    assert log_data["action"] == "test"
