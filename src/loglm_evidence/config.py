from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
import os

import yaml


@dataclass
class PublishConfig:
    enabled: bool = False
    remote: str = ""
    branch: str = "main"
    path_prefix: str = "digests"
    use_gh: bool = False


@dataclass
class EvidenceConfig:
    auto_seal: bool = False
    fail_on_missing: bool = False
    publish: PublishConfig = field(default_factory=PublishConfig)


def config_path() -> Path:
    return Path(os.path.expanduser("~/.config/loglm/evidence.yaml"))


def load_config() -> EvidenceConfig:
    path = config_path()
    if not path.exists():
        return EvidenceConfig()
    raw = yaml.safe_load(path.read_text()) or {}
    pub = raw.get("publish") or {}
    return EvidenceConfig(
        auto_seal=bool(raw.get("auto_seal", False)),
        fail_on_missing=bool(raw.get("fail_on_missing", False)),
        publish=PublishConfig(
            enabled=bool(pub.get("enabled", False)),
            remote=str(pub.get("remote", "")),
            branch=str(pub.get("branch", "main")),
            path_prefix=str(pub.get("path_prefix", "digests")),
            use_gh=bool(pub.get("use_gh", False)),
        ),
    )
