# Interface validation

2026-12-06: Claude Code documents plugin manifests, namespaced skills and marketplace manifests with relative plugin sources. See https://code.claude.com/docs/en/plugins and https://code.claude.com/docs/en/plugin-marketplaces. Local validation remains pending.

Codex: local smoke tests recorded in project context support exec, read-only sandbox, ephemeral sessions and Luna medium. Read-only is not a read-access boundary. Verify isolation and configuration before enabling the adapter.

Gemini: https://geminicli.com/docs/cli/headless/ documents noninteractive output. https://geminicli.com/docs/cli/plan-mode/ documents automatic transition to YOLO in noninteractive plan execution; plan alone is insufficient. https://geminicli.com/docs/cli/sandbox/ describes platform-specific boundaries, including broad reads in the default macOS profile. Do not enable provider execution until scope controls are verified. Existing Gemini companion integration is not assumed portable.

Stage 1: package and selector scaffold; dependency diagnostics only. Stage 2: validated adapters with equivalent authorized input, explicit failures and synthetic tests. Stage 3: benchmark and release review. Update 2026-12-06: provider execution and local installation have since been exercised on macOS; see LOCAL_VALIDATION.md and BENCHMARK.md. The Gemini sections above describe standalone-CLI documentation that is not used; the plugin uses the Companion `gemini:gemini-rescue` subagent.
