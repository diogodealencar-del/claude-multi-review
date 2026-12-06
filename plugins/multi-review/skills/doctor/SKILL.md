---
name: doctor
description: Check reviewer interfaces without sending project data.
disable-model-invocation: true
---

Check Git, Python 3.10+ and Codex using command -v and version commands. For Gemini check whether the documented gemini:gemini-rescue subagent is exposed in the current session. Standalone gemini is not required. Do not invoke the subagent to test availability. If availability cannot be determined, report unknown, not missing. Suggest the user explicitly run /gemini:setup --check for a live authenticated diagnostic; do not run it on their behalf. Report each provider independently. Do not install, authenticate, inspect credentials, read project files or invoke models. This diagnostic does not certify authentication or confidentiality isolation.
