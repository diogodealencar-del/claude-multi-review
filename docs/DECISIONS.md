# Decisions

Proposed: repository claude-multi-review; MIT license; English primary docs, Portuguese secondary docs; private development then public release after review; first planned tag v0.1.0-beta. No automatic fixes. Provider selection explicit. Diff-first. No additional API key required only where supported authenticated flows permit it. Luna medium remains a candidate, not an established default. Gemini adapter and marketplace compatibility are open decisions.

Approved 2026-12-06: authorized review replaces mandatory confidentiality isolation. Require explicit consent for each exact diff and provider, disclose residual filesystem/network access, retain read-only invocation and no automatic changes. GPT Luna medium is a provisional configurable development default; Gemini uses the documented companion rescue subagent. Publication still requires separate approval.
