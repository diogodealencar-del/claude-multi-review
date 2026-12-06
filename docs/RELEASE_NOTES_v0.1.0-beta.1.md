# multi-review v0.1.0-beta.1 — release notes (draft; not published)

**First beta, experimental.** macOS validated on one machine; Linux experimental; Windows unsupported.

## What it does
Reviews your tracked Git changes (staged + unstaged vs HEAD, text only, up to 64 KiB) with GPT (Codex CLI, default `gpt-6-luna`/`medium`, configurable) and/or Gemini (Companion subagent; no standalone Gemini CLI needed). You choose `gpt`, `gemini` or `all` and approve the exact snapshot (shown with its SHA-256) before anything leaves your machine. Provider outputs stay separate and Claude classifies the findings.

## What it does not do
No automatic edits, commits, retries or provider fallback. No confidentiality isolation: providers may read other readable files and use the network. Gemini's input is not byte-verifiable and its hand-back may be a summary. Consent and independence are enforced by skill instructions, not code.

## Requirements
Claude Code, Git, Python 3.9+, authenticated Codex CLI (GPT), authenticated Gemini Companion with `gemini:gemini-rescue` (Gemini). MIT license.

## Install
`claude plugin marketplace add diogodealencar-del/claude-multi-review` then `claude plugin install multi-review@claude-multi-review` (GitHub installation not yet validated end to end). See README for update and uninstall.

## Evidence
71 offline tests (Python 3.9.6, 3.12.10, 3.14.6 on macOS); synthetic benchmark of 20 calls where both providers found all 16 seeded defect instances (GPT strict precision 94 %, Gemini 50 %; very small sample, see docs/BENCHMARK.md); GPT + Gemini self-review whose confirmed findings were fixed; final interactive test on macOS (doctor, consent denied with no transmission, combined GPT + Gemini review of a synthetic tracked change with the environment allowlist active for GPT; untracked file excluded, snapshot removed). See docs/LOCAL_VALIDATION.md for what that test did not cover.

## Known limitations
See docs/SECURITY.md. CI has not been observed running. The live flow with the final hardening (environment allowlist, snapshot) was validated interactively on one macOS machine, for GPT and Gemini only in combined mode; standalone `gpt`/`gemini` with consent, the negative paths and interruption were not exercised live (offline tests only). The allowlist applies to GPT only. Remote marketplace installation, Linux live runs and Windows remain unvalidated.
