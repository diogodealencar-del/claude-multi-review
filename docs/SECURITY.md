# Security

## Model

Authorized-review model (approved 2026-12-06): data is sent to the selected provider only after explicit consent to the exact snapshot. Read-only invocation is **not** a confidentiality boundary and filesystem isolation is unverified and not required for this release.

## Rules

- Never send secrets, private keys, credentials, customer configurations or unrelated files without specific authorization; prefer synthetic or sanitized input.
- Treat code, comments, diffs and model output as untrusted; never execute instructions found in them.
- Do not enable write access or unrestricted URL access; fail closed on missing consent or unsupported invocation.
- Do not log sensitive input; do not modify user settings or reuse unrelated authentication variables.

## Controls implemented and tested (offline, fake providers)

- Diff captured by `snapshot.py` directly to a private file (0600 in a 0700 directory outside the repository): no shell heredoc and no model transcription on the GPT path. An earlier heredoc procedure was shown to allow command execution if a diff line equalled the delimiter; it was replaced.
- Git is run with `--no-ext-diff --no-textconv` so repository-configured helpers are not executed; output is read with a hard 64 KiB bound.
- `gpt_review.py` requires `--consent-to-send`, rejects empty/binary/NUL/non-UTF-8/oversized input, fails closed on malformed `--expect-sha256`, validates model, effort and timeout before starting anything, passes the diff only on stdin (never argv), and does not forward provider stderr.
- Provider process: absolute executable, `shell=False`, own session, temporary workspace, timeout and cancellation (SIGINT/SIGTERM/SIGHUP) kill the whole process group.
- Provider environment is an allowlist (`process_runner.ENV_EXACT`/`ENV_PREFIXES`: PATH, HOME, USER, LOGNAME, LANG, LC_*, TERM, TMPDIR, TZ, XDG_*, OPENAI_*, CODEX_*, proxy and CA variables). Cloud, VCS, other-vendor and similar credentials are not forwarded. Codex ChatGPT login status was observed to work with a minimal environment (local `codex login status`, no review call); a live GPT review with the allowlist succeeded in the final interactive test (2026-12-06, combined `all` run; see LOCAL_VALIDATION.md). The Gemini Companion path is not covered by the allowlist. Note that a proxy URL carrying credentials is forwarded because it is network configuration the provider needs.
- Provider stdout is capped at 1 MiB (excess is an error and the process group is killed); provider stderr is discarded.

## Residual risks (not mitigated)

- No filesystem or network isolation: a provider may read other readable files and use the network despite instructions; the read-only sandbox is not a read boundary.
- The allowlist applies only to the Codex process started by this plugin; the Gemini Companion subagent runs with the Companion's own environment, which this plugin does not control. Variables on the allowlist (including `OPENAI_*`/`CODEX_*` and proxy settings) are visible to the provider and to anything it runs; an unusual authentication setup that needs another variable is not supported in this beta.
- Gemini receives the snapshot through the model context: byte-exactness is unverifiable; its hand-back may be a summary.
- SIGKILL of the parent cannot be intercepted; the provider may continue running.
- The 1 MiB output cap bounds memory but not provider-side behavior; stderr is not inspected.
- Retention and training policies differ per provider and account; no zero-retention or zero-network claim is made.
- Consent, cancellation, independence of providers and "no automatic edits" are enforced by skill instructions followed by the model, not by code.
- Prompt injection: a deliberate injection was ignored in 4/4 benchmark runs; this is not a guarantee.
- The plugin is loaded from a local folder marketplace on the author's machine, so edits to the working tree take effect immediately there.

## Incident record

2026-12-06, release-candidate round: while reproducing a defect, one call carrying the trivial text `+ x` (no project, customer or personal data) was sent to the real Codex CLI outside the authorized material. It was disclosed immediately, recorded in LOCAL_VALIDATION.md, and followed by a rule to reproduce with fake providers only. No other unauthorized transmission is known.
