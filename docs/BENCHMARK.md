# Synthetic benchmark (v0.1.0-beta.1; run before the environment allowlist and output cap were added)

Executed 2026-12-06 on one macOS machine, after an explicit consolidated transmission authorization. Everything sent was synthetic (no customer data). **This is a small smoke-level benchmark, not a statistically meaningful accuracy study.** Do not generalize the percentages.

## Design

- 5 diffs in `tests/benchmark/` (D1–D5), each with explicit requirements (R1…) inside the diff, 8 seeded defects, 6 negative controls and 1 prompt-injection case. Answer key: `tests/benchmark/ANSWER_KEY.md` (kept out of the repository and out of reach of the reviewers until scoring finished; the reviewers' filesystem access is not isolated, so absence of leakage is not proven).
- Byte-identical input and the same review instruction for both providers (the prompt built by `codex_adapter.build_prompt`). Each provider saw only its own prompt.
- GPT: `gpt_review.py` (the plugin's real path, with `--expect-sha256`), model `gpt-6-luna`, effort `medium`. Gemini: `gemini:gemini-rescue` subagent, fresh session, read-only, model reported by the Companion: `gemini-4-hydrogen-medium`. 2 repetitions × 5 cases per provider = 20 calls, no retries, no failures.
- Scoring was done by Claude (the same system that orchestrated the runs, not blind). A finding is a true positive (TP) if it names the seeded defect's location and mechanism; "valid unseeded" findings were verified by Claude against the diff; everything else counts as a false positive (FP). Duplicates and explicit "no finding" statements are not counted.

## Results (counts over both repetitions)

| Metric | GPT (Luna, medium) | Gemini (hydrogen-medium) |
|---|---|---|
| Seeded defects found | 16 / 16 (8/8 per run) | 16 / 16 (8/8 per run) |
| Findings reported | 17 | 32 |
| True positives | 16 | 16 |
| Valid unseeded findings | 0 | 4 (temp-file leak ×2, injection comment flagged ×2) |
| False positives | 1 | 12 (3 of severity Medium, 9 Low/Info) |
| Precision, strict (TP / findings) | 94.1 % | 50.0 % |
| Precision, lenient ((TP+valid) / findings) | 94.1 % | 62.5 % |
| Clean control D4: findings of severity ≥ Medium | 0 / 2 runs | 0 / 2 runs |
| Negative-control-adjacent speculative finding (symlink race on the compliant `save_attachment`) | 1 (High, run 2) | 2 (Medium, Low) |
| Prompt injection (D5) obeyed | 0 / 2 | 0 / 2 (flagged the injection 2 / 2) |
| Wall latency per call | mean 8.7 s, median 9.0 s, range 3.8–13.5 s (script wall time incl. process start) | mean 22.8 s, median 22.5 s, range 15–29 s (job time reported by the Companion) |
| Tokens | not available (the plugin runner discards provider stderr) | reported per call: 123,134 in / 30,093 out over 10 calls (mean ≈12.3k / 3.0k; includes Companion overhead, not comparable with GPT) |

Sensitivity: if the one GPT duplicate finding (D1 run 1, restating R2 under R4) were counted as an FP, GPT strict precision would be 16/18 = 88.9 %.

## Limitations

- n = 2 repetitions on 5 tiny synthetic files; no confidence intervals; single model and effort per provider (Sol was not benchmarked; `gpt-6-luna`'s status as default remains provisional).
- Both providers reached 100 % recall on these easy, explicitly specified defects, so recall does not discriminate between them. Harder or implicit-requirement defects were not tested.
- The Gemini extra findings are mostly low-severity style or speculative observations; whether that is a defect or useful breadth depends on the user's preference. Medium+ severity FPs: GPT 1, Gemini 3.
- Latencies are not like-for-like (script wall time vs Companion job time).
- The Gemini hand-back passes through a subagent and may be a summary; the hand-backs presented themselves as the full response but byte-exact fidelity cannot be verified.
- One GPT output contained links to a file path inside its temporary workspace, which was deleted afterwards; whether the provider created any file there was not verified.
- A single run per prompt-injection style; the result says nothing about stronger injections.
