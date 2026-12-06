# Codex adapter development

The initial Python standard-library module builds an argv vector and a bounded review prompt. It does not execute Codex or transmit data. The review skill remains disabled for provider execution.

Candidate model: gpt-6-luna, medium reasoning. The caller must select a supported model; syntactic validation is not a model availability check. The 64 KiB UTF-8 diff limit is a provisional MVP choice, not a provider token limit. Oversized input is rejected rather than silently truncated.

Before enabling execution, verify the installed CLI's stdin contract, supported flags and model availability, authentication, configuration inheritance, filesystem read isolation, network/tool controls and timeout behavior. A temporary directory and read-only sandbox alone are insufficient. Prompt instructions are not enforcement. No credentials or project data should be sent during these tests.

Run offline unit tests from repository root: `python3 -m unittest discover -s tests -v`. These tests cover command construction and prompt bounds only. They do not certify actual provider behavior. No additional Python packages required.
