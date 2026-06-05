import json
from pathlib import Path

from loglm_evidence.digest import commit_digest

FIXTURE = Path(__file__).parent / "fixtures" / "bundle_golden.json"


def test_commit_digest_golden():
    data = json.loads(FIXTURE.read_text())
    assert (
        commit_digest(data)
        == "sha256:ad6a3c6e525dbf83cbb420426e612fed8087ce9a6e0af3c423b18ea2933fc910"
    )
