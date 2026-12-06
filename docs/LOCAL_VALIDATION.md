# Local validation gate

Functional development preview; do not publish until release gates and human approval are complete.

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
