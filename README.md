# Claude Multi Review

Experimental independent diff review for Claude Code using OpenAI Codex and Google Gemini Companion. Functional macOS acceptance test completed; not yet a public release.

## Requirements

Claude Code, Git, Python 3.10+, authenticated Codex CLI for GPT, and an installed authenticated Gemini Companion exposing gemini:gemini-rescue for Gemini. Use your own accounts; availability and quotas vary. No custom API gateway or credential store.

## Development installation

Clone the authorized repository, switch to feat/multi-review-mvp and run from your target repository:

```sh
claude --plugin-dir /absolute/path/to/claude-multi-review/plugins/multi-review
```

## Usage

- /multi-review:doctor
- /multi-review:review (interactive selection)
- /multi-review:review gpt
- /multi-review:review gemini
- /multi-review:review all
- /multi-review:review gpt --model gpt-6-luna --effort medium

Review scope is tracked staged and unstaged changes relative to HEAD, excluding untracked files and submodules. Binary, empty, truncated and oversized diffs are rejected. Maximum 64 KiB. Preview and explicitly authorize the exact snapshot before transmission. GPT model and effort are provisional defaults.

## Security

Read-only is not a confidentiality boundary. Providers may access additional readable files or network resources; isolation is not verified. Do not use sensitive repositories if this residual risk is unacceptable. No automatic edits, commits, retries or provider substitution. Gemini hand-back may be a summary rather than verbatim output. See [security](docs/SECURITY.md).

## Status

22 offline tests and macOS integrated synthetic Git diff acceptance reported successful. Linux live integration, permanent marketplace installation, broader quality benchmark and release approval remain pending. [Português](README.pt-BR.md).
