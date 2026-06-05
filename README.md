# loglm-evidence

Evidence Bundle sealing and verification for [loglm](https://github.com/ks91/loglm) sessions.

## Install

```bash
pip install -e .
```

## Usage

```bash
loglm-evidence seal --log-file logs/loglm-claude-log-....txt
loglm-evidence verify
loglm-evidence publish   # requires ~/.config/loglm/evidence.yaml
loglm-evidence status
```

Or via loglm (after integration):

```bash
loglm --evidence
loglm evidence verify
```

## Demo: tamper detection

```bash
loglm-evidence seal --log-file logs/your-session.txt
loglm-evidence verify          # OK
# edit .loglm/evidence/<session-id>/bundle.json
loglm-evidence verify          # exit 2 — digest mismatch
```

## Configuration

`~/.config/loglm/evidence.yaml`:

```yaml
auto_seal: false
fail_on_missing: false
publish:
  enabled: false
  remote: "git@github.com:YOU/ai-evidence-digests.git"
  branch: main
  path_prefix: digests
```

## Scope (v0)

- Local Evidence Bundle + CommitDigest (SHA-256)
- Tamper detection via `verify`
- Optional publish of **digest only** to your public Git repo

## Out of scope / future work

**How to deliver a CommitDigest to multiple independent entities** so each can later prove it received or recorded that digest. Transport is unspecified (signed APIs, P2P, organizational protocols, personal ledgers, etc.). Git publish in v0 is a single-actor example (α), not multi-party attestation.

See design spec in the loglm repo: `docs/superpowers/specs/2026-06-05-loglm-evidence-bundle-design.md`.
