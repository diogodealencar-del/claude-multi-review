# Claude Multi Review

Claude Code plugin for **independent, consent-gated diff review** by OpenAI Codex (GPT) and Google Gemini Companion. Version `0.1.0-beta.1` (pre-release). [Português](README.pt-BR.md).

| Platform | Status |
|---|---|
| macOS | Validated (one machine; Claude Code 2.1.337, Codex CLI 0.174.0) |
| Linux | Experimental: offline CI passed; no live validation |
| Windows | Not supported |

## Requirements

Claude Code, Git, Python 3.9+ (offline tests pass on 3.9.6, 3.12.10 and 3.14.6 on macOS), an authenticated Codex CLI for GPT, and an installed, authenticated Gemini Companion plugin exposing the `gemini:gemini-rescue` subagent for Gemini (the standalone Gemini CLI is not required). Use your own accounts; availability and quotas vary. No API gateway, server or credential store is added.

## Install

```sh
claude plugin marketplace add diogodealencar-del/claude-multi-review
claude plugin install multi-review@claude-multi-review --scope user
```

Restart Claude Code, then run `/multi-review:doctor`. Installation from the GitHub marketplace was validated on macOS, including the doctor and combined GPT + Gemini smoke test, while the repository was private and authenticated. Anonymous installation after publication has not been independently tested.

## Update

```sh
claude plugin marketplace update claude-multi-review
claude plugin update multi-review@claude-multi-review
```

Restart Claude Code to apply the update.

## Uninstall

```sh
claude plugin uninstall multi-review@claude-multi-review
claude plugin marketplace remove claude-multi-review
```

## Use

- `/multi-review:doctor` checks local interfaces without sending anything.
- `/multi-review:review` (interactive selection), `/multi-review:review gpt`, `gemini` or `all`. For GPT: `--model MODEL` and `--effort low|medium|high`; defaults `gpt-6-luna` / `medium` (configurable, provisional).
- `--smoke` sends a fixed synthetic diff instead of your changes.

Scope: tracked staged and unstaged changes relative to HEAD; untracked files and submodules are excluded. Binary, empty, non-UTF-8 and over-64 KiB diffs are rejected, never truncated. The diff is captured once into a private temporary file with its SHA-256 (`snapshot.py`); you read the exact content and authorize that snapshot; GPT receives the same bytes on stdin with the hash enforced; Gemini receives the snapshot through the model context. Nothing is sent without your explicit consent. There are no retries, no provider substitution, and no automatic edits or commits. Findings from each provider are shown separately and classified by Claude.

## Security and limitations

Read-only is **not** a confidentiality boundary: providers may read other readable files and use the network despite instructions. The GPT process receives only an allowlisted set of environment variables (provider auth, proxy/CA and locale settings; unrelated credentials are not forwarded), its output is capped at 1 MiB, and cancellation or timeout kills its process group. SIGKILL of the parent cannot be intercepted. Gemini's hand-back may be a summary and its input is not byte-verifiable. Consent, cancellation and provider independence are enforced by skill instructions, not by code. Avoid sensitive repositories if that is unacceptable. Full list: [SECURITY](docs/SECURITY.md).

## Status

71 offline tests; synthetic benchmark (small sample) and a GPT + Gemini self-review were executed ([BENCHMARK](docs/BENCHMARK.md), [TEST_PLAN](docs/TEST_PLAN.md)). CI passed on the pull request and main branch (Ubuntu 24.04 and macOS, Python 3.9 and 3.12). See [CHANGELOG](CHANGELOG.md), [ROADMAP](docs/ROADMAP.md) and [RELEASE_PROCESS](docs/RELEASE_PROCESS.md). License: MIT.
