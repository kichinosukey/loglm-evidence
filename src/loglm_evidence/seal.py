from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
import sys

from loglm_evidence.bundle import build_bundle
from loglm_evidence.digest import commit_digest
from loglm_evidence.paths import evidence_dir_for_session
from loglm_evidence.session import session_id_from_log_path


def seal_session(
    *,
    work_dir: Path,
    log_file: Path,
    agent: str,
    started_at: str,
    ended_at: str,
    loglm_version: str,
) -> int:
    if not log_file.exists() or log_file.stat().st_size == 0:
        print(f"error: log file missing or empty: {log_file}", file=sys.stderr)
        return 1

    session_id = session_id_from_log_path(log_file)
    ev_dir = evidence_dir_for_session(work_dir, session_id)
    manifest_path = ev_dir / "manifest.json"
    if manifest_path.exists():
        print(f"error: session already sealed: {session_id}", file=sys.stderr)
        return 3

    bundle = build_bundle(
        work_dir=work_dir,
        log_file=log_file,
        agent=agent,
        started_at=started_at,
        ended_at=ended_at,
        loglm_version=loglm_version,
    )
    digest = commit_digest(bundle)
    ev_dir.mkdir(parents=True, exist_ok=True)
    (ev_dir / "bundle.json").write_text(json.dumps(bundle, indent=2) + "\n")
    manifest = {
        "schema_version": 1,
        "session_id": session_id,
        "algorithm": "sha256",
        "digest": digest,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"sealed: {session_id} digest={digest}")
    return 0
