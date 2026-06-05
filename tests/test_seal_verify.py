import json
from pathlib import Path

from loglm_evidence.seal import seal_session
from loglm_evidence.verify import verify_session


def test_seal_and_verify_ok(tmp_path):
    work = tmp_path / "proj"
    logs = work / "logs"
    logs.mkdir(parents=True)
    log_file = logs / "loglm-claude-log-20260605-120000-pid42.txt"
    log_file.write_text("session output\n")
    code = seal_session(
        work_dir=work,
        log_file=log_file,
        agent="claude",
        started_at="2026-06-05T10:00:00+09:00",
        ended_at="2026-06-05T11:00:00+09:00",
        loglm_version="0.2.0",
    )
    assert code == 0
    session_id = "loglm-claude-log-20260605-120000-pid42"
    ev_dir = work / ".loglm" / "evidence" / session_id
    assert (ev_dir / "bundle.json").exists()
    assert (ev_dir / "manifest.json").exists()
    assert verify_session(work_dir=work, session_id=session_id) == 0


def test_verify_fails_after_tamper(tmp_path):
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
    session_id = "loglm-claude-log-20260605-120000-pid42"
    bundle_path = work / ".loglm" / "evidence" / session_id / "bundle.json"
    bundle = json.loads(bundle_path.read_text())
    bundle["agent"] = "tampered"
    bundle_path.write_text(json.dumps(bundle, indent=2))
    assert verify_session(work_dir=work, session_id=session_id) == 2
