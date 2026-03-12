import json
import os
import shutil
import tempfile
from unittest.mock import patch

import pytest


def test_setup_logging_creates_log_directory():
    """setup_logging() creates the logs/ directory if it doesn't exist."""
    tmp = tempfile.mkdtemp()
    log_path = os.path.join(tmp, "subdir", "test.log")
    try:
        with patch("app.logging.logger.get_settings") as mock_settings:
            mock_settings.return_value.log_file = log_path
            import app.logging.logger as logger_mod
            old_configured = logger_mod._configured
            logger_mod._configured = False
            old_handlers = logger_mod.copilot_logger.handlers[:]
            try:
                logger_mod.setup_logging()
                assert os.path.isdir(os.path.join(tmp, "subdir"))
            finally:
                logger_mod._configured = old_configured
                logger_mod.copilot_logger.handlers = old_handlers
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_log_request_success(caplog):
    """log_request logs a structured JSON record at INFO for success."""
    from app.logging.logger import log_request, copilot_logger, setup_logging

    setup_logging()

    with caplog.at_level("INFO", logger="copilot"):
        log_request({
            "query": "What is travel policy?",
            "role": "Employee",
            "retrieved_doc_ids": ["DOC-003"],
            "tools_called": ["policy_search"],
            "latency_ms": 500,
            "status": "success",
        })

    assert any("success" in r.message for r in caplog.records if r.name == "copilot")


def test_log_request_error(caplog):
    """log_request logs at ERROR level for status=error."""
    from app.logging.logger import log_request, setup_logging

    setup_logging()

    with caplog.at_level("ERROR", logger="copilot"):
        log_request({
            "query": "bad query",
            "role": "Employee",
            "status": "error",
            "error": "Something broke",
        })

    error_records = [r for r in caplog.records if r.name == "copilot" and r.levelname == "ERROR"]
    assert len(error_records) > 0
    assert "error" in error_records[0].message


def test_log_request_contains_required_fields(caplog):
    """Logged record contains all required fields."""
    from app.logging.logger import log_request, setup_logging

    setup_logging()

    with caplog.at_level("INFO", logger="copilot"):
        log_request({
            "query": "approval thresholds",
            "role": "Procurement",
            "retrieved_doc_ids": ["DOC-001"],
            "tools_called": ["erp_po_lookup", "policy_search"],
            "latency_ms": 1200,
            "status": "success",
        })

    copilot_records = [r for r in caplog.records if r.name == "copilot"]
    assert len(copilot_records) > 0
    data = json.loads(copilot_records[-1].message)
    assert "timestamp" in data
    assert data["query"] == "approval thresholds"
    assert data["role"] == "Procurement"
    assert data["retrieved_doc_ids"] == ["DOC-001"]
    assert data["tools_called"] == ["erp_po_lookup", "policy_search"]
    assert data["latency_ms"] == 1200
    assert data["status"] == "success"
