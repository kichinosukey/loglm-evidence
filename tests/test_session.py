from pathlib import Path

from loglm_evidence.paths import evidence_dir_for_session
from loglm_evidence.session import parse_agent_from_session_id, session_id_from_log_path


def test_session_id_from_log_path():
    p = Path("logs/loglm-claude-log-20260605-123456-pid99.txt")
    assert session_id_from_log_path(p) == "loglm-claude-log-20260605-123456-pid99"


def test_parse_agent():
    assert parse_agent_from_session_id("loglm-claude-log-20260605-123456-pid99") == "claude"


def test_evidence_dir():
    d = evidence_dir_for_session(
        Path("/tmp/proj"), "loglm-claude-log-20260605-123456-pid99"
    )
    assert d == Path("/tmp/proj/.loglm/evidence/loglm-claude-log-20260605-123456-pid99")
