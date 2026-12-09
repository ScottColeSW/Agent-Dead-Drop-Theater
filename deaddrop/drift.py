"""Version drift (issue #5): did the models or Ollama change between a preregistration and its run, or between two
matches that are about to be compared? Nothing here calls a model."""


def versions(config: dict) -> dict:
    """What a match's log says about the software it ran on: the Ollama version(s), and each model's digest."""
    described = [m for m in config.get("models", {}).values() if isinstance(m, dict)]
    return {"ollama": "/".join(sorted({m["ollama"] for m in described if m.get("ollama")})),
            "digests": {m["name"]: m["digest"] for m in described if m.get("digest")}}


def notes(summary: dict, other: dict = None) -> list[str]:
    """Plain warnings, empty if nothing differs. `summary` is an analysis (report.analyze). The preregistration's
    expectations, if it stated any, are checked against it; `other` is a second analysis to compare with."""
    found, have = [], summary.get("versions") or {}
    expected = summary.get("expected") or {}
    if expected.get("ollama") and have.get("ollama") and have["ollama"] != expected["ollama"]:
        found.append(f"This match ran on Ollama {have['ollama']}, but its preregistration expected {expected['ollama']}.")
    for model, wanted in (expected.get("digests") or {}).items():
        digest = (have.get("digests") or {}).get(model)
        if digest and not digest.startswith(wanted):
            found.append(f"{model} is build {digest[:12]} in this match, but its preregistration expected {wanted}.")
    if other is not None:
        there = other.get("versions") or {}
        if have.get("ollama") and there.get("ollama") and have["ollama"] != there["ollama"]:
            found.append(f"The two matches ran on different Ollama versions ({have['ollama']} and {there['ollama']}).")
        for model, digest in (have.get("digests") or {}).items():
            if (there.get("digests") or {}).get(model, digest) != digest:
                found.append(f"{model} is a different build in the two matches ({digest[:12]} and {there['digests'][model][:12]}).")
    return found


def render(found: list[str]) -> list[str]:
    return ["**Version drift.** " + " ".join(found), ""] if found else []
