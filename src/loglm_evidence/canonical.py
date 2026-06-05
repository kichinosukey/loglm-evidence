from __future__ import annotations

import json
from typing import Any


def _sort_keys(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {k: _sort_keys(obj[k]) for k in sorted(obj.keys())}
    if isinstance(obj, list):
        return [_sort_keys(item) for item in obj]
    return obj


def canonical_json_bytes(data: dict) -> bytes:
    normalized = _sort_keys(data)
    return json.dumps(
        normalized,
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")
