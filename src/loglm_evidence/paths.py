from __future__ import annotations

from pathlib import Path


def evidence_root(work_dir: Path) -> Path:
    return work_dir / ".loglm" / "evidence"


def evidence_dir_for_session(work_dir: Path, session_id: str) -> Path:
    return evidence_root(work_dir) / session_id
