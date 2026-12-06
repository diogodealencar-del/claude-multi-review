# Changelog

## 0.1.0-beta.1 — first beta (pre-release; future tag `v0.1.0-beta.1`, not yet created)

Not published. Platforms: macOS validated, Linux experimental, Windows unsupported. See docs/LOCAL_VALIDATION.md for what was and was not validated.

### Added
- `/multi-review:review` and `/multi-review:doctor` skills: explicit `gpt`, `gemini` or `all`, consent to the exact snapshot, no retries, no provider fallback, no automatic edits.
- `snapshot.py`: captures the tracked diff (staged + unstaged vs HEAD) to a private temporary file with size and SHA-256; rejects non-Git, no HEAD, no changes, binary, NUL, non-UTF-8 and over-64 KiB diffs; never executes repository-configured diff helpers.
- `gpt_review.py` options `--expect-sha256` (fail-closed hash binding) and early validation of model, effort, timeout.
- 71 offline tests (22 before), including fake-provider end-to-end tests for argv/stdin separation, injection inertness, timeout and cancellation.
- Synthetic benchmark fixtures and answer key (`tests/benchmark/`), `docs/BENCHMARK.md`.
- Manifest metadata: author, license, keywords, marketplace description.
- Provider process hardening: allowlisted environment (provider auth, proxy/CA and locale variables only) and a 1 MiB cap on provider output.
- `docs/RELEASE_PROCESS.md`: install/update/uninstall, publication commands and the final interactive validation.

### Fixed
- Provider and its child processes were orphaned when the runner was interrupted (SIGINT/SIGTERM/SIGHUP); now the whole process group is killed.
- Real-diff procedure used a model-typed heredoc: a diff line equal to the delimiter could execute commands and exact preservation was not guaranteed; replaced by file-based snapshot + hash.
- Invalid UTF-8 on stdin produced a traceback; CRLF was translated to LF; NUL bytes were accepted.
- Empty `--expect-sha256` silently skipped verification (found by Gemini review).
- Invalid `--model` exited with 3 after creating a workspace; kill errors other than "no such process" aborted cleanup; snapshot directory leaked on write failure; git output was read unbounded; provider output and environment were unbounded/inherited.
- Docs: stale "pending/not executed" statements corrected; Python requirement stated as 3.9+ with the tested versions.

### Removed
- `gemini_adapter.py` (unused; Gemini runs through the Companion subagent). No references remained in code, tests or skills.

### Known limitations
See docs/SECURITY.md (no isolation, Gemini path not byte-verifiable and outside the environment allowlist, SIGKILL of the parent) and docs/ROADMAP.md (Linux live validation, remote install, CI observation, Windows).
