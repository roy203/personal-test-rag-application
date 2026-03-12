import json
import logging
import os
from datetime import datetime, timezone
from pathlib import Path

from app.config import get_settings

_configured = False
copilot_logger = logging.getLogger("copilot")


def setup_logging() -> None:
    """Configure dual-handler logging (stdout + file). Safe to call multiple times."""
    global _configured
    if _configured:
        return

    settings = get_settings()
    log_dir = Path(settings.log_file).parent
    log_dir.mkdir(parents=True, exist_ok=True)

    copilot_logger.setLevel(logging.INFO)
    formatter = logging.Formatter("%(asctime)s %(levelname)s %(message)s")

    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)
    copilot_logger.addHandler(stream_handler)

    file_handler = logging.FileHandler(settings.log_file, encoding="utf-8")
    file_handler.setFormatter(formatter)
    copilot_logger.addHandler(file_handler)

    _configured = True


def log_request(data: dict) -> None:
    """Log a structured request record."""
    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "query": data.get("query", ""),
        "role": data.get("role", ""),
        "retrieved_doc_ids": data.get("retrieved_doc_ids", []),
        "tools_called": data.get("tools_called", []),
        "latency_ms": data.get("latency_ms", 0),
        "status": data.get("status", "success"),
    }

    if data.get("error"):
        record["error"] = data["error"]

    line = json.dumps(record)

    if record["status"] == "error":
        copilot_logger.error(line)
    else:
        copilot_logger.info(line)
