# Codex adapter development

`codex_adapter.py` builds the argv vector and a bounded review prompt and does not execute anything. `gpt_review.py` runs it through `process_runner.py` only with `--consent-to-send`, reading the diff from stdin (optionally bound to `--expect-sha256`); the review skill gates it behind explicit user consent to the exact snapshot.

Candidate model: gpt-6-luna, medium reasoning. The caller must select a supported model; syntactic validation is not a model availability check. The 64 KiB UTF-8 diff limit is a provisional MVP choice, not a provider token limit. Oversized input is rejected rather than silently truncated.

Verified locally (Codex 0.174.0): `exec` flags `--cd --sandbox --ephemeral --ignore-user-config --skip-git-repo-check --model -c` exist and `gpt-6-luna` answered 12 calls in the release-candidate round. Remaining open items from the original checklist: verify the installed CLI's stdin contract, supported flags and model availability, authentication, configuration inheritance, filesystem read isolation, network/tool controls and timeout behavior. A temporary directory and read-only sandbox alone are insufficient. Prompt instructions are not enforcement. No credentials or project data should be sent during these tests.

Run offline unit tests from repository root: `python3 -m unittest discover -s tests -v` (71 tests, fake providers only). They do not certify actual provider behavior. No additional Python packages required.
