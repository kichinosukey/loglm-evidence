from __future__ import annotations

import hashlib

from loglm_evidence.canonical import canonical_json_bytes


def commit_digest(bundle: dict) -> str:
    raw = canonical_json_bytes(bundle)
    hex_digest = hashlib.sha256(raw).hexdigest()
    return f"sha256:{hex_digest}"
