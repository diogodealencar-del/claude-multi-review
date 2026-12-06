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
