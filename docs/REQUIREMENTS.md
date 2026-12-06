# Requirements

MVP: native plugin packaging; interactive provider selection and explicit arguments; dependency diagnostics; diff review; configurable supported GPT model and effort; independent raw results and concise consolidated findings; clear failure messages; no silent fallback. A missing provider must not prevent using the other provider when explicitly selected.

Each finding should include severity, file/line evidence, impact, confidence and remediation suggestion. Distinguish confirmed, probable, inconclusive, false positive and out of scope. Never approve or apply changes automatically.

Later scope: last commit and explicitly authorized full project review; broader platform support; optional Gemini model selection if supported. Initial target macOS/Linux, neither certified yet. No custom server, telemetry, API gateway or credential store.
