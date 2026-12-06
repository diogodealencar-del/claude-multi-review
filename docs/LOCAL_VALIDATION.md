# Local validation gate

Release candidate v0.1.0-beta.1 (unpublished). Older sections below are historical records and are not rewritten; the last section reflects the current state. Do not publish until human approval.

From a clean clone of the development branch, run:
```sh
python3 -m unittest discover -s tests -v
claude --help
codex exec --help
command -v gemini
```

Validate plugin loading with the installed Claude Code's documented plugin-dir option, if present. Run doctor and selection commands only. No real project diff should be transmitted.

Historical initial release gates (superseded where noted below): provider interfaces, isolation, synthetic tests, error handling, benchmark and human approval. Do not enable live execution merely because offline tests pass.

## Observed macOS results (2026-12-06)

11 offline tests passed. Claude Code 2.1.337 loaded the plugin using --plugin-dir; doctor and interactive three-provider selector worked. Codex 0.174.0 supports stdin prompt and required flags. Gemini companion 0.3.29 reports authenticated Antigravity CLI 1.5.24 and gemini-4-hydrogen-medium; setup smoke passed in 6 seconds. Standalone gemini is absent. Prefer the companion's documented subagent interface over internal cache paths. Companion reports runtime version newer than its tested 1.5.20. These observations do not establish scope isolation or actual multi-review execution. Keep live adapters disabled until validated.

## Integrated smoke results (2026-12-06)

22 local unit tests passed at 16a61eb. User-reported Claude Code smoke tests succeeded for GPT, Gemini and both providers at e9db79f. GPT exited 0; Gemini rescue reported completion with gemini-4-hydrogen-medium. Combined output separated both results and assessed their evidence. Gemini identified an inconsistent synthetic hunk header, corrected subsequently. The Gemini hand-back may be a summary rather than verbatim output. These tests demonstrate functional invocation, not enforced confidentiality isolation, absence of all filesystem access, or review accuracy. Real project review remains disabled. Before enabling it, establish enforceable scope boundaries or obtain an explicit architectural decision changing the isolation requirement and document residual risks. No release authorized.

## Approved architecture update

User approved authorized review on 2026-12-06. Mandatory confidentiality isolation gate is superseded; disclose residual access and require per-review consent. Historical smoke results above remain unchanged. Real diff mode requires acceptance tests before release.

## Real diff acceptance

At acc8335, user reported successful combined review of a tracked synthetic Git change from a / b to a / 0. Consent preceded execution, GPT exited 0, Gemini completed, and Claude confirmed the defect while separating redundant and inconclusive findings. No modifications were reported. This is functional acceptance, not independent verification of filesystem behavior or general review accuracy. Remaining gates: permanent marketplace installation, negative-path acceptance, benchmark, release review and explicit publication approval.

## Permanent installation

User reported successful local marketplace registration, user-scope installation of 0.1.0-beta.1, enabled status and interactive selector in a normal Claude session. Remote marketplace installation remains untested. Doctor updated to detect the actual Companion interface rather than standalone Gemini.

## Release-candidate validation (2026-12-06, macOS, Claude Code 2.1.337, Codex 0.174.0, Python 3.12.10)

- `claude plugin validate` passes for plugin and marketplace manifests (advisory only: no icon). `claude plugin list` shows `multi-review@claude-multi-review` 0.1.0-beta.1 enabled at user scope, read from the working-tree folder.
- 71 offline tests pass on Python 3.9.6, 3.12.10 and 3.14.6 (suite grew from 22 to 71; the last 6 cover the environment allowlist and the output cap added after the provider rounds). Defects found and fixed by this round: orphaned provider after cancellation; heredoc command-injection/transcription risk in the real-diff procedure; invalid UTF-8 traceback; CRLF translation of stdin; NUL accepted; empty `--expect-sha256` skipped the hash check (found by Gemini); invalid model exit code; non-OSError-safe kill; snapshot directory leak; unbounded git capture. Details in CHANGELOG and the release report.
- Benchmark: 20 calls, no failures ([BENCHMARK](BENCHMARK.md)). Self-review: 1 GPT + 1 Gemini call on a 53,728-byte payload; working-tree hash identical before and after all provider calls (no modifications by providers or by the orchestrator in that window).
- Disclosure: during the investigation of the empty-hash defect one extra call with the trivial text `+ x` was sent to the real Codex by mistake (no project data). Nothing else outside the authorized material was transmitted.
- Not validated: Linux, remote marketplace installation, CI execution, Windows, Sol/high effort, behavior with other provider versions. Live `/multi-review:review` through the skill after the procedure change was not re-run interactively (the user must run it once; see release report).
- After the provider rounds, two small mitigations were added without new provider calls: provider environment allowlist and 1 MiB output cap. `codex login status` (local, no review call) reported the ChatGPT login both with the normal and with a minimal environment. The live behavior of GPT reviews with the allowlist is untested until the interactive test in RELEASE_PROCESS.md.
- `gemini_adapter.py` removed (no references in code, tests or skills).

## Final interactive test (2026-12-06, macOS, Claude Code session, Codex 0.174.0, Python 3.12.10)

Approved by the user. Tested code: the uncommitted working tree on top of `7f7e24c` (the release-candidate changes were not yet committed, so no commit hash identifies them). The installed `multi-review@claude-multi-review` 0.1.0-beta.1 plugin was used in a disposable synthetic Git repository with one tracked change in `calc.py` (`return a / b` → `return a / 0`) and one untracked file. This fixture differs from the `a // b` example in RELEASE_PROCESS.md step 2; the procedure is otherwise the same.

Results recorded from the session log:

- `/multi-review:doctor` found Git, Python 3.12.10 and Codex 0.174.0 and reported the `gemini:gemini-rescue` subagent as exposed, without invoking any provider.
- `/multi-review:review gpt` with consent **denied**: the full 160-byte snapshot and its SHA-256 were shown, no provider was invoked, nothing was transmitted, and the snapshot file and its directory were removed.
- `/multi-review:review all` with consent **given**: a new snapshot with the same content, 160 bytes and the same SHA-256, was shown in full before consent. Both providers ran once each, with no retries or fallback, and neither saw the other's output.
  - GPT `gpt-6-luna`/`medium` exited 0 with `--expect-sha256` bound to the approved snapshot. This was the first live review with the provider environment allowlist, and Codex authentication worked under it.
  - The Gemini Companion completed with `gemini-4-hydrogen-medium`. Its output came back through the subagent hand-back and may be a summary rather than verbatim output. Its input passed through the model context and is not byte-verifiable.
- Both providers identified the synthetic defect. Claude reproduced it locally and classified the findings: one confirmed defect, one inconclusive inference and one out-of-scope finding about ordinary language behavior. The two providers disagreed on severity.
- The untracked file was not included in either snapshot.
- The provider outputs were presented separately and labelled as untrusted.
- The snapshot file and directory were removed after the combined review.
- No file of the synthetic project was changed (user-reported; the orchestrator made no edits, and no post-run `git status` or hash comparison is recorded).

This section supersedes the earlier statements that the live skill flow after the procedure change was not re-run interactively, and that GPT with the allowlist was untested. The superseded statements are in the release-candidate validation section above.

Not covered by this interactive test (RELEASE_PROCESS.md step 2):
- `gpt` alone with consent given; GPT ran only inside `all`.
- `gemini` alone.
- Negative paths: no tracked changes, and a directory that is not a Git work tree.
- Esc/Ctrl-C during the provider wait, with the leftover-process check.
- A manual `shasum` comparison against `SNAPSHOT_SHA256`.
- The independent check, from another terminal, that no `multi-review-snapshot-*` directory remained.

Offline tests cover the negative paths and the cancellation behavior, but they were not exercised live. The allowlist was exercised for GPT only; the Gemini Companion's environment remains outside it.

All limitations recorded above still apply: no confidentiality isolation; Gemini not byte-verifiable; consent and independence enforced by skill instructions, not code; CI not observed; remote marketplace installation untested; Linux live run, Windows and Sol/high effort not validated; and the earlier `+ x` disclosure. This is functional acceptance on one macOS machine, not verification of filesystem behavior or general review accuracy. No commit, push, merge, tag or publication has been made.
