from __future__ import annotations

from pathlib import Path


def list_sessions(work_dir: Path) -> list[str]:
    root = work_dir / ".loglm" / "evidence"
    if not root.exists():
        return []
    return sorted(
        p.name
        for p in root.iterdir()
        if p.is_dir() and (p / "manifest.json").exists()
    )
