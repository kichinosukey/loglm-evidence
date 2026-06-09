import json
from pathlib import Path

from loglm_evidence.digest import commit_digest

FIXTURE = Path(__file__).parent / "fixtures" / "bundle_golden.json"


def test_commit_digest_golden():
    data = json.loads(FIXTURE.read_text())
    assert (
        commit_digest(data)
        == "sha256:b97dbb5dabec0f5a74b9c3bb936baa0548e3e4fe36b7672c7248956952656909"
    )
