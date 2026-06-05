from __future__ import annotations

from pathlib import Path


def session_id_from_log_path(log_path: Path) -> str:
    return log_path.stem


def parse_agent_from_session_id(session_id: str) -> str:
    parts = session_id.split("-")
    if len(parts) >= 2 and parts[0] == "loglm":
        return parts[1]
    return "unknown"
