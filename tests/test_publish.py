import json
import subprocess
from pathlib import Path

from loglm_evidence.config import PublishConfig
from loglm_evidence.publish import publish_session
from loglm_evidence.seal import seal_session


def _init_bare_remote(tmp_path: Path) -> Path:
    remote = tmp_path / "remote.git"
    subprocess.run(["git", "init", "--bare", str(remote)], check=True, capture_output=True)
    return remote


def test_publish_pushes_digest_json(tmp_path):
    work = tmp_path / "proj"
    logs = work / "logs"
    logs.mkdir(parents=True)
    log_file = logs / "loglm-claude-log-20260605-120000-pid42.txt"
    log_file.write_text("session output\n")
    seal_session(
        work_dir=work,
        log_file=log_file,
        agent="claude",
        started_at="2026-06-05T10:00:00+09:00",
        ended_at="2026-06-05T11:00:00+09:00",
        loglm_version="0.2.0",
    )
    remote = _init_bare_remote(tmp_path)
    clone = tmp_path / "clone"
    subprocess.run(["git", "clone", str(remote), str(clone)], check=True, capture_output=True)
    subprocess.run(["git", "config", "user.email", "t@example.com"], cwd=clone, check=True)
    subprocess.run(["git", "config", "user.name", "test"], cwd=clone, check=True)
    subprocess.run(
        ["git", "commit", "--allow-empty", "-m", "init"], cwd=clone, check=True, capture_output=True
    )
    subprocess.run(["git", "push", "origin", "HEAD:main"], cwd=clone, check=True, capture_output=True)

    cfg = PublishConfig(enabled=True, remote=str(remote), branch="main", path_prefix="digests")
    session_id = "loglm-claude-log-20260605-120000-pid42"
    assert (
        publish_session(
            work_dir=work, session_id=session_id, publish=cfg, cache_dir=tmp_path / "cache"
        )
        == 0
    )

    check = tmp_path / "check"
    subprocess.run(["git", "clone", str(remote), str(check)], check=True, capture_output=True)
    files = list((check / "digests").rglob("*.json"))
    assert len(files) == 1
    published = json.loads(files[0].read_text())
    manifest = json.loads(
        (work / ".loglm/evidence" / session_id / "manifest.json").read_text()
    )
    assert published["digest"] == manifest["digest"]
