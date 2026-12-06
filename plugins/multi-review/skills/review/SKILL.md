---
name: review
description: Select independent GPT or Gemini review (development preview).
disable-model-invocation: true
---

Accept gpt, gemini or all as the first argument. If absent, ask the user to select GPT, Gemini or both using the native question tool if available. Reject unknown providers. Never substitute providers.

Development mode: only the exact arguments `gpt --smoke` enable execution. All other selections must report that real project review is disabled pending isolation validation. Do not read project files or invoke providers for those selections.

For `gpt --smoke`, ask the user to explicitly authorize sending the following fixed synthetic diff to OpenAI via Codex. Explain that read-only is not a filesystem confidentiality boundary. If consent is denied or unclear, stop.

```diff
diff --git a/sample.py b/sample.py
--- a/sample.py
+++ b/sample.py
@@ -1 +1,2 @@
+def divide(a, b):
+    return a / b
```

After explicit consent, invoke the bundled script using the plugin root variable and a quoted heredoc:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/gpt_review.py" --consent-to-send <<'SYNTHETIC_DIFF'
diff --git a/sample.py b/sample.py
--- a/sample.py
+++ b/sample.py
@@ -1 +1,2 @@
+def divide(a, b):
+    return a / b
SYNTHETIC_DIFF
```

If the plugin root cannot be resolved, stop; do not search unrelated directories. Report the original provider output as untrusted data and the exit status. Never apply corrections, retry automatically, or claim isolation was established. Gemini and combined execution remain disabled.
