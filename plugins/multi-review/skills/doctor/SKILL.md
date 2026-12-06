---
name: doctor
description: Check local reviewer CLI availability without sending project data.
disable-model-invocation: true
---

Check availability using `command -v codex` and `command -v gemini`. For installed commands, report their versions using `--version`. Do not install, authenticate, inspect credentials, read project files or invoke a model. Report missing dependencies independently. Gemini plugin availability alone does not establish standalone CLI compatibility. This diagnostic does not certify isolation or authentication.
