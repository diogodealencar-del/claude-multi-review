"""Offline consolidation helper; the live flow is described in SKILL.md and does not call it."""
from dataclasses import dataclass

PROVIDERS = {"gpt": ("gpt",), "gemini": ("gemini",), "all": ("gpt", "gemini")}


def select_providers(selection: str) -> tuple[str, ...]:
    if selection not in PROVIDERS:
        raise ValueError("Select gpt, gemini or all explicitly")
    return PROVIDERS[selection]


@dataclass(frozen=True)
class Result:
    provider: str
    status: str
    output: str


def consolidate(selection: str, results: list[Result]) -> str:
    expected = select_providers(selection)
    by_provider = {}
    for result in results:
        if result.provider not in expected or result.provider in by_provider:
            raise ValueError("Unexpected or duplicate provider result")
        if result.status not in ("ok", "error", "timeout", "unavailable"):
            raise ValueError("Unknown result status")
        by_provider[result.provider] = result
    sections = []
    for provider in expected:
        result = by_provider.get(provider)
        if result is None:
            sections.append(f"{provider}: unavailable (no result)")
        else:
            sections.append(f"{provider}: {result.status}\n{result.output}")
    return "\n\n".join(sections)
