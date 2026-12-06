# Proposed architecture

Claude Code plugin -> coordinator -> provider adapters -> separate findings -> Claude consolidation -> human decision.

Validate native marketplace layout and skill invocation before writing manifests. Proposed namespace: multi-review. Commands: /multi-review:review and /multi-review:doctor. Support gpt, gemini, all. Use native selector if supported; otherwise ask a concise question. No silent default provider.

Codex candidate invocation: `codex exec --sandbox read-only --ephemeral --ignore-user-config -c 'approval_policy="never"' -c 'model_reasoning_effort="medium"' --model gpt-6-luna`. Verify options and model availability locally. Do not hardcode account paths. Prefer passing an authorized, sanitized diff to a temporary isolated workspace over granting access to the original repository. Use a temporary workspace for Codex; prompts are not enforcement. Filesystem confidentiality isolation is not a release requirement under the approved authorized-review model. Gemini adapter must use a documented supported interface, not internal cache paths or bypasses. Require explicit per-review consent to the exact material and disclose residual access risks. Stop if consent or supported read-only invocation is unavailable.

Both providers receive equivalent authorized material, without seeing one another's findings. Handle timeout, authentication failure, unsupported models and partial results explicitly.

Implemented flow (v0.1.0-beta.1): `snapshot.py` captures the tracked diff to a private file and reports size and SHA-256; the skill shows it and asks for consent; `gpt_review.py` sends the same bytes (hash-checked) to Codex through `process_runner.py`; Gemini receives the snapshot through the Companion subagent; Claude consolidates. Provider selection, consent, independence and consolidation are skill procedure; `coordinator.py` is an offline helper and is not part of the live flow.
