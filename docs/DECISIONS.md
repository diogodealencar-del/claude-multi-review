# Decisions

Proposed: repository claude-multi-review; MIT license; English primary docs, Portuguese secondary docs; private development then public release after review; first planned tag v0.1.0-beta (superseded: see 2026-12-06 final decisions). No automatic fixes. Provider selection explicit. Diff-first. No additional API key required only where supported authenticated flows permit it. Luna medium remains a candidate, not an established default. Gemini adapter and marketplace compatibility are open decisions.

Approved 2026-12-06: authorized review replaces mandatory confidentiality isolation. Require explicit consent for each exact diff and provider, disclose residual filesystem/network access, retain read-only invocation and no automatic changes. GPT Luna medium is a provisional configurable development default; Gemini uses the documented companion rescue subagent. Publication still requires separate approval.

2026-12-06 (release-candidate work): the user ratified replacing the heredoc/transcription procedure with `snapshot.py` plus `--expect-sha256`, and kept `gemini_adapter.py` as UNUSED code (superseded by the final decisions below). Publication remains unapproved.

2026-12-06 final decisions for the first beta (approved by the user): version `0.1.0-beta.1` with future tag `v0.1.0-beta.1`; `gemini_adapter.py` removed after confirming no references; `gpt-6-luna` with `medium` stays the configurable default; Gemini only through the Companion (no standalone CLI); macOS validated, Linux experimental; MIT; distribution through the Claude Code marketplace from GitHub. Environment allowlist and a 1 MiB output cap were added as small hardening; deeper isolation was not attempted.
