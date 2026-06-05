from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path
import sys

from loglm_evidence.config import load_config
from loglm_evidence.publish import publish_session
from loglm_evidence.seal import seal_session
from loglm_evidence.session import parse_agent_from_session_id, session_id_from_log_path
from loglm_evidence.status import list_sessions
from loglm_evidence.verify import verify_session


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="loglm-evidence")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_seal = sub.add_parser("seal")
    p_seal.add_argument("--log-file", type=Path, required=True)
    p_seal.add_argument("--work-dir", type=Path, default=Path.cwd())
    p_seal.add_argument("--agent", default="")
    p_seal.add_argument("--started-at", default="")
    p_seal.add_argument("--ended-at", default="")
    p_seal.add_argument("--loglm-version", default="0.2.0")

    p_verify = sub.add_parser("verify")
    p_verify.add_argument("session_id", nargs="?")
    p_verify.add_argument("--work-dir", type=Path, default=Path.cwd())

    p_publish = sub.add_parser("publish")
    p_publish.add_argument("session_id", nargs="?")
    p_publish.add_argument("--work-dir", type=Path, default=Path.cwd())

    p_status = sub.add_parser("status")
    p_status.add_argument("--work-dir", type=Path, default=Path.cwd())

    args = parser.parse_args(argv)
    cfg = load_config()

    if args.cmd == "seal":
        log_file = args.log_file.resolve()
        work_dir = args.work_dir.resolve()
        session_id = session_id_from_log_path(log_file)
        agent = args.agent or parse_agent_from_session_id(session_id)
        now = datetime.now(timezone.utc).astimezone().isoformat()
        started = args.started_at or now
        ended = args.ended_at or now
        return seal_session(
            work_dir=work_dir,
            log_file=log_file,
            agent=agent,
            started_at=started,
            ended_at=ended,
            loglm_version=args.loglm_version,
        )

    if args.cmd == "verify":
        session_id = args.session_id
        if not session_id:
            sessions = list_sessions(args.work_dir)
            if len(sessions) != 1:
                print("error: specify session_id", file=sys.stderr)
                return 1
            session_id = sessions[0]
        return verify_session(work_dir=args.work_dir.resolve(), session_id=session_id)

    if args.cmd == "publish":
        session_id = args.session_id
        if not session_id:
            sessions = list_sessions(args.work_dir)
            if len(sessions) != 1:
                print("error: specify session_id", file=sys.stderr)
                return 1
            session_id = sessions[0]
        cache = Path.home() / ".cache" / "loglm-evidence" / "publish"
        return publish_session(
            work_dir=args.work_dir.resolve(),
            session_id=session_id,
            publish=cfg.publish,
            cache_dir=cache,
        )

    if args.cmd == "status":
        for sid in list_sessions(args.work_dir):
            print(sid)
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
