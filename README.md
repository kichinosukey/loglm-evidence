# loglm-evidence

Evidence Bundle sealing and verification for [loglm](https://github.com/ks91/loglm) sessions.

## Install

```bash
pip install -e .
```

## Usage

```bash
loglm-evidence seal --log-file logs/loglm-claude-log-....txt
loglm-evidence verify <session_id>
loglm-evidence publish <session_id>   # requires ~/.config/loglm/evidence.yaml
loglm-evidence status
```

## Relationship to loglm

`loglm-evidence` is a standalone CLI. It does not require a patched loglm to use `seal`, `verify`, or `publish` directly.

Optional integration with loglm (auto-seal on session exit and `loglm evidence *` subcommands) requires a loglm build that delegates to `loglm-evidence`. [Upstream loglm](https://github.com/ks91/loglm) does not include this integration today. An example integration lives in the [kichinosukey/loglm](https://github.com/kichinosukey/loglm) fork; merging into upstream is a separate maintainer decision.

## Demo: tamper detection

```bash
loglm-evidence seal --log-file logs/your-session.txt
loglm-evidence verify <session_id>          # OK
# edit .loglm/evidence/<session-id>/bundle.json
loglm-evidence verify <session_id>          # exit 2 — digest mismatch
```

## Configuration

`~/.config/loglm/evidence.yaml`:

```yaml
auto_seal: false
fail_on_missing: false
publish:
  enabled: true
  remote: "git@github.com:YOU/ai-evidence-digests.git"
  branch: main
  path_prefix: digests
```

The publish remote must already have at least one commit on the target branch (for example an initial README commit on `main`).

## Scope (v0)

- Local Evidence Bundle + CommitDigest (SHA-256)
- Tamper detection via `verify`
- Optional publish of **digest only** to your Git repo
- Bundle metadata uses log paths relative to the session work directory; absolute paths are not stored

## Out of scope / future work

**How to deliver a CommitDigest to multiple independent entities** so each can later prove it received or recorded that digest. Transport is unspecified (signed APIs, P2P, organizational protocols, personal ledgers, etc.). Git publish in v0 is a single-actor example (α), not multi-party attestation.
