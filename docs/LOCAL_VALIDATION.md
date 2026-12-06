# Local validation gate

This draft is an offline scaffold, not a functioning reviewer. Do not merge or publish as a working plugin.

From a clean clone of the development branch, run:
```sh
python3 -m unittest discover -s tests -v
claude --help
codex exec --help
command -v gemini
```

Validate plugin loading with the installed Claude Code's documented plugin-dir option, if present. Run doctor and selection commands only. No real project diff should be transmitted.

Remaining release gates: documented Gemini stdin and tool restrictions; Codex stdin and tool restrictions; verified filesystem isolation on each supported OS; authenticated synthetic provider tests; timeout and error handling for real processes; benchmark; human approval. Do not enable live execution merely because offline tests pass.

## Observed macOS results (2026-12-06)

11 offline tests passed. Claude Code 2.1.337 loaded the plugin using --plugin-dir; doctor and interactive three-provider selector worked. Codex 0.174.0 supports stdin prompt and required flags. Gemini companion 0.3.29 reports authenticated Antigravity CLI 1.5.24 and gemini-4-hydrogen-medium; setup smoke passed in 6 seconds. Standalone gemini is absent. Prefer the companion's documented subagent interface over internal cache paths. Companion reports runtime version newer than its tested 1.5.20. These observations do not establish scope isolation or actual multi-review execution. Keep live adapters disabled until validated.
