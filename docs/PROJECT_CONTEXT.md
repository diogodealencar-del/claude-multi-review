# Project context

Goal: distribute a portable Claude Code plugin for independent GPT and Gemini reviews, using users' existing authenticated CLI tools when supported. Avoid a hosted gateway or custom credential storage.

## Recorded experiments

In one macOS environment, Claude Code 2.1.336, Codex CLI 0.174.0 and Gemini integration gemini@gemini-cc 0.3.29 were reported installed. Codex authenticated via ChatGPT. An isolated smoke test selected gpt-6.2-sol automatically (11,546 reported tokens, reasoning none). A second isolated test explicitly selected gpt-6-luna, reasoning medium, approval never, read-only sandbox and returned CODEX_LUNA_OK (11,047 reported tokens). These tests establish connectivity only, not review quality, cost savings or general account eligibility. Versions and model identifiers must be revalidated.

The existing Gemini integration exposed a native user-only review command and a read-only rescue subagent. Do not bypass disable-model-invocation or other permission restrictions. Portable integration and authentication remain unverified. No integrated plugin or comparative benchmark has been completed.

## Intended workflow

Select GPT, Gemini or both in Claude Code; select scope and supported model settings; explicitly authorize external disclosure; obtain independent findings; consolidate critically without automatic changes. Prefer a diff to a full repository. Luna medium is a candidate economical default, subject to benchmark. Sol medium is a candidate stronger default; high is reserved for complex reviews.
