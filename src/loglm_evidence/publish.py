from __future__ import annotations

import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

from loglm_evidence.config import PublishConfig
from loglm_evidence.paths import evidence_dir_for_session


def _run(cmd: list[str], *, cwd: Path) -> None:
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"command failed: {' '.join(cmd)}\n{proc.stderr}")


def publish_session(
    *,
    work_dir: Path,
    session_id: str,
    publish: PublishConfig,
    cache_dir: Path,
) -> int:
    if not publish.enabled or not publish.remote:
        print(
            "error: publish.remote is not configured in ~/.config/loglm/evidence.yaml",
            file=sys.stderr,
        )
        return 1

    ev_dir = evidence_dir_for_session(work_dir, session_id)
    bundle = json.loads((ev_dir / "bundle.json").read_text())
    manifest = json.loads((ev_dir / "manifest.json").read_text())

    ended_at = bundle["ended_at"]
    dt = datetime.fromisoformat(ended_at)
    rel_path = f"{publish.path_prefix}/{dt.year:04d}/{dt.month:02d}/{session_id}.json"
    record = {
        "schema_version": 1,
        "session_id": session_id,
        "digest": manifest["digest"],
        "agent": bundle["agent"],
        "ended_at": ended_at,
        "bundle_ref": f"local:.loglm/evidence/{session_id}/",
    }

    repo_dir = cache_dir / "publish-checkout"
    if not (repo_dir / ".git").exists():
        repo_dir.mkdir(parents=True, exist_ok=True)
        _run(["git", "clone", publish.remote, str(repo_dir)], cwd=cache_dir)
    _run(["git", "fetch", "origin"], cwd=repo_dir)
    _run(["git", "checkout", publish.branch], cwd=repo_dir)
    _run(["git", "pull", "--ff-only", "origin", publish.branch], cwd=repo_dir)

    out_file = repo_dir / rel_path
    out_file.parent.mkdir(parents=True, exist_ok=True)
    out_file.write_text(json.dumps(record, indent=2) + "\n")
    _run(["git", "add", rel_path], cwd=repo_dir)
    _run(
        [
            "git",
            "-c",
            "user.email=loglm-evidence@local",
            "-c",
            "user.name=loglm-evidence",
            "commit",
            "-m",
            f"digest: {session_id}",
        ],
        cwd=repo_dir,
    )
    _run(["git", "push", "origin", publish.branch], cwd=repo_dir)
    print(f"published: {rel_path}")
    return 0
