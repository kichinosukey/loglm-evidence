import json
from pathlib import Path

from loglm_evidence.canonical import canonical_json_bytes

FIXTURE = Path(__file__).parent / "fixtures" / "bundle_golden.json"


def test_canonical_json_is_stable():
    data = json.loads(FIXTURE.read_text())
    first = canonical_json_bytes(data)
    second = canonical_json_bytes(json.loads(FIXTURE.read_text()))
    assert first == second
    assert first == (
        b'{"agent":"claude","ended_at":"2026-06-05T11:00:00+09:00",'
        b'"outputs":{"primary":"log_file"},"provenance":{"log_file":"logs/x.txt",'
        b'"log_sha256":"abc","loglm_version":"0.2.0"},"schema_version":1,'
        b'"session_id":"loglm-claude-log-20260605-123456-pid1",'
        b'"started_at":"2026-06-05T10:00:00+09:00","work_dir":"/tmp/proj"}'
    )
