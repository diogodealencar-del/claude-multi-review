# Acceptance plan and results

Offline suite: `python3 -m unittest discover -s tests -v` (71 tests; stdlib only; synthetic data; no real provider is contacted). Passed on Python 3.9.6, 3.12.10 and 3.14.6 on macOS (2026-12-06). CI is defined in `.github/workflows/unit-tests.yml` (Python 3.9 and 3.12, ubuntu and macOS) but has never been observed running.

| # | Plan item | Result |
|---|---|---|
| 1 | Manifests and installation | `claude plugin validate` passes for plugin and marketplace (only the optional icon advisory remains). Local-folder marketplace install reported working. Clean-environment and remote installation: **not tested**. |
| 2 | Diagnostics without exposing credentials | `doctor` is a read-only procedure; Gemini Companion detected by its subagent, not a standalone binary. Authenticated/missing-provider matrix on other machines: not tested. |
| 3 | gpt/gemini/all, cancellation, invalid arguments, unsupported models | Argument, consent, model, effort, timeout and hash validation covered by unit and fake-provider tests. User refusal/cancellation of the consent prompt and provider selection are skill procedure (LLM-followed), covered only by the earlier manual acceptance, not by automated tests. Unsupported model at the provider surfaces as a generic provider error, no fallback (fake-provider test). |
| 4 | Scope, no writes, no commits, no fallback, no cross-provider leakage | Snapshot scope and rejections tested against throwaway repos; fake-provider tests assert argv/stdin separation, temporary workspace cleanup, no change in the project directory, single invocation on failure. Provider-side filesystem behavior is **not verified** (approved residual risk). Cross-provider independence is a skill procedure; verified manually only. |
| 5 | Benchmark | Executed at smoke level: [BENCHMARK](BENCHMARK.md). Sol/high not run. |
| 6 | Timeouts, errors, partial results, malicious instructions | Timeout kills the whole provider process tree; SIGINT/SIGTERM/SIGHUP cancellation kills it too (regression-checked against the previous runner); partial results covered by `coordinator` tests (helper not used by the live flow). Injection in reviewed files: hostile diff is inert in argv/shell (tests) and both providers ignored a deliberate injection (benchmark D5, 2/2 each). |
| 7 | Docs and clean installation per platform | macOS only. Linux: not tested. |

Also covered offline: environment allowlist (unrelated credentials do not reach the provider; provider-auth variables do), 1 MiB output cap, 64 KiB prompt round trip without stdin deadlock.

Not covered by automation: SIGKILL of the parent (the provider may be orphaned), a live review with the environment allowlist (exercised once for GPT in the final interactive test, not automated), Windows, real Codex/Gemini behavior drift between versions.
