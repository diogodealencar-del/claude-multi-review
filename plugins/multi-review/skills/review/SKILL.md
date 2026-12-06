---
name: review
description: Select independent GPT or Gemini review of an authorized diff (development preview).
disable-model-invocation: true
---

Accept `gpt`, `gemini`, or `all` as the first argument. If absent, ask the user to select GPT, Gemini or both; use a native question tool if available. Reject unknown providers. Do not choose a default or silently substitute providers.

This scaffold has no validated provider adapters. Report the selected provider and explain that execution is not yet enabled. Do not read project files, transmit data, invoke providers, modify files or claim a review occurred. Use `/multi-review:doctor` for dependency diagnostics.
