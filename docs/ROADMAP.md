# Roadmap

Status as of 2026-12-06 (v0.1.0-beta.1, release candidate, unpublished).

1. Verify official documentation and CLI compatibility — done for this macOS environment (`claude plugin validate` clean except an optional icon; Codex 0.174.0 flags verified).
2. Minimal plugin and dependency diagnostics — done (`doctor`).
3. GPT adapter and safe scoped input — done (`snapshot.py`, `gpt_review.py`, hash-bound stdin).
4. Supported Gemini adapter — done through the Companion subagent; the unused `gemini_adapter.py` was removed.
5. Selection and independent consolidation — done as skill procedure (not enforced by code; `coordinator.py` is an offline helper only).
6. Acceptance tests and comparative benchmark — done at smoke level ([BENCHMARK](BENCHMARK.md)); not done: Sol/high-effort comparison, harder defects, more repetitions.
7. Security and portability review — done for macOS (GPT + Gemini self-review, [SECURITY](SECURITY.md)); Linux live run and Windows not done (Linux is experimental, Windows unsupported).
8. Publish private beta; public only after explicit owner approval — pending. Nothing is committed, tagged or published.

Decided: version `0.1.0-beta.1`, tag `v0.1.0-beta.1`, MIT, macOS validated / Linux experimental, `gpt-6-luna`+`medium` configurable default, Gemini through the Companion only.

Final interactive test — done and approved by the user on 2026-12-06 (doctor; `gpt` with consent denied; `all` with consent, both providers; see [LOCAL_VALIDATION](LOCAL_VALIDATION.md)). Not exercised live: `gpt` and `gemini` alone with consent, negative paths, interrupt/orphan check.

Open before publication (see RELEASE_PROCESS.md): commit the release candidate and update the existing PR #1 (no new PR); observe CI on ubuntu and macOS; validate installation from the GitHub marketplace after merge.

Possible later work (not in this release): environment control for the Gemini path, Linux live validation, last-commit and full-project scopes, Gemini model selection, plugin icon.
