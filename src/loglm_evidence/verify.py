from __future__ import annotations

import json
from pathlib import Path
import sys

from loglm_evidence.digest import commit_digest
from loglm_evidence.paths import evidence_dir_for_session


def verify_session(*, work_dir: Path, session_id: str) -> int:
    ev_dir = evidence_dir_for_session(work_dir, session_id)
    bundle_path = ev_dir / "bundle.json"
    manifest_path = ev_dir / "manifest.json"
    if not bundle_path.exists() or not manifest_path.exists():
        print(f"error: evidence not found for session {session_id}", file=sys.stderr)
        return 1
    bundle = json.loads(bundle_path.read_text())
    manifest = json.loads(manifest_path.read_text())
    recomputed = commit_digest(bundle)
    if recomputed != manifest["digest"]:
        print("error: digest mismatch (bundle may have been tampered)", file=sys.stderr)
        print(f"  manifest:   {manifest['digest']}", file=sys.stderr)
        print(f"  recomputed: {recomputed}", file=sys.stderr)
        return 2
    print(f"verified: {session_id}")
    return 0
