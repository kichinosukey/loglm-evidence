#!/usr/bin/env bash
# End-to-end demo: seal → verify → tamper → verify (exit 2) → publish to bare git remote.
set -uo pipefail

WORKDIR="$(mktemp -d)"
trap 'rm -rf "$WORKDIR"' EXIT
cd "$WORKDIR"
mkdir -p logs

NOW="$(date +%Y%m%d-%H%M%S)"
LOG="logs/loglm-cursor-log-${NOW}-pid$$.txt"
printf '===== loglm e2e test =====\n' >"$LOG"
printf 'simulated agent output\n' >>"$LOG"

echo "=== 1. seal ==="
loglm-evidence seal --log-file "$LOG" --agent cursor \
  --started-at "2026-06-05T10:00:00+09:00" \
  --ended-at "2026-06-05T11:00:00+09:00"
SESSION="$(basename "$LOG" .txt)"

echo "=== 2. verify OK ==="
loglm evidence verify "$SESSION"

echo "=== 3. tamper bundle ==="
python3 - <<PY
import json
from pathlib import Path
p = Path(".loglm/evidence/${SESSION}/bundle.json")
b = json.loads(p.read_text())
b["agent"] = "tampered"
p.write_text(json.dumps(b, indent=2))
PY

echo "=== 4. verify must fail with exit 2 ==="
set +e
loglm evidence verify "$SESSION"
RC=$?
set -e
if [[ "$RC" -ne 2 ]]; then
  echo "FAIL: expected exit 2, got $RC" >&2
  exit 1
fi
echo "OK: tamper detected (exit 2)"

echo "=== 5. publish to bare git remote ==="
REMOTE="$WORKDIR/remote.git"
git init --bare "$REMOTE" >/dev/null
SEED="$WORKDIR/seed"
git clone "$REMOTE" "$SEED" >/dev/null
git -C "$SEED" config user.email "e2e@test"
git -C "$SEED" config user.name "e2e"
git -C "$SEED" commit --allow-empty -m init >/dev/null
git -C "$SEED" push origin HEAD:main >/dev/null

CFG="$WORKDIR/evidence.yaml"
cat >"$CFG" <<YAML
publish:
  enabled: true
  remote: $REMOTE
  branch: main
  path_prefix: digests
YAML

LOG2="logs/loglm-cursor-log-${NOW}-pid$$-pub.txt"
printf 'publish test\n' >"$LOG2"
loglm-evidence seal --log-file "$LOG2" --agent cursor \
  --started-at "2026-06-05T10:00:00+09:00" \
  --ended-at "2026-06-05T11:00:00+09:00"
SESSION2="$(basename "$LOG2" .txt)"

# publish using explicit config via env override pattern: copy to temp HOME
export HOME="$WORKDIR/home"
mkdir -p "$HOME/.config/loglm"
cp "$CFG" "$HOME/.config/loglm/evidence.yaml"
export PATH="${PATH}"

loglm evidence publish "$SESSION2"

CHECK="$WORKDIR/check"
git clone "$REMOTE" "$CHECK" >/dev/null
echo "=== published ==="
find "$CHECK/digests" -name '*.json' -print -exec cat {} \;

echo ""
echo "E2E demo passed."
