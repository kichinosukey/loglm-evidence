from __future__ import annotations

import hashlib
from pathlib import Path

from loglm_evidence.session import session_id_from_log_path


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def build_bundle(
    *,
    work_dir: Path,
    log_file: Path,
    agent: str,
    started_at: str,
    ended_at: str,
    loglm_version: str,
) -> dict:
    session_id = session_id_from_log_path(log_file)
    rel_log = str(log_file.relative_to(work_dir))
    return {
        "schema_version": 1,
        "session_id": session_id,
        "agent": agent,
        "work_dir": str(work_dir.resolve()),
        "started_at": started_at,
        "ended_at": ended_at,
        "provenance": {
            "log_file": rel_log,
            "log_sha256": sha256_file(log_file),
            "loglm_version": loglm_version,
        },
        "outputs": {"primary": "log_file"},
    }
