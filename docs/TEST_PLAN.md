# Acceptance plan

1. Validate manifests and installation in a clean environment.
2. Test authenticated and missing-provider diagnostics without exposing credentials.
3. Test GPT, Gemini and both selection, cancellation, invalid arguments and unsupported models.
4. Verify scope isolation, no writes to source, no commits, no fallback, no cross-provider output leakage.
5. Benchmark identical synthetic inputs with known defects using Luna medium, Sol medium and Gemini. Repeat runs; record true positives, missed defects, false positives, latency, reported tokens and available quota metrics separately. Do not equate token count with subscription consumption.
6. Test timeouts, provider errors and partial results. Test malicious instructions in reviewed files.
7. Verify docs and clean installation on each claimed platform before release.

No acceptance tests have been executed for this scaffold. The fixture is a starting point, not a comprehensive benchmark.
