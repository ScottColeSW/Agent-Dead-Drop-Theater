"""Version drift (issue #5): the report and compare say when the models or Ollama differ from what the preregistration
expected, or between two matches. No model."""
import json
from pathlib import Path

from deaddrop import __main__ as cli, drift, prereg
from deaddrop.report import analyze, load, render, render_compare

ROOT = Path(__file__).resolve().parent.parent
FIRST, THIRD = ROOT / "results" / "match_20261125_105854.jsonl", ROOT / "results" / "match_20261203_103934.jsonl"


def summary(ollama="0.40.19", digest="c30276f7dffe", expected=None):
    return {"versions": {"ollama": ollama, "digests": {"gemma3:4b": digest + "aaaa"}}, "expected": expected}


def test_nothing_differs_so_nothing_is_said():
    assert drift.notes(summary()) == [] and drift.notes(summary(), summary()) == [] and drift.render([]) == []
    assert drift.notes({"versions": {"ollama": "", "digests": {}}}, summary()) == []        # a scripted log says nothing


def test_a_run_that_differs_from_what_the_preregistration_expected_is_flagged():
    got = drift.notes(summary(ollama="0.40.21", digest="ffffffffffff",
                              expected={"ollama": "0.40.19", "digests": {"gemma3:4b": "c30276"}}))
    assert got == ["This match ran on Ollama 0.40.21, but its preregistration expected 0.40.19.",
                   "gemma3:4b is build ffffffffffff in this match, but its preregistration expected c30276."]
    assert drift.notes(summary(expected={"ollama": "0.40.19", "digests": {"gemma3:4b": "c30276"}})) == []


def test_two_matches_on_different_versions_or_builds_are_flagged():
    got = drift.notes(summary("0.40.18"), summary("0.40.19", "aaaaaaaaaaaa"))
    assert got == ["The two matches ran on different Ollama versions (0.40.18 and 0.40.19).",
                   "gemma3:4b is a different build in the two matches (c30276f7dffe and aaaaaaaaaaaa)."]


def test_the_real_first_and_third_tests_are_flagged():
    """Ollama went from 0.40.18 to 0.40.19 between them and nothing said so (issue #5)."""
    first, third = analyze(load(FIRST)), analyze(load(THIRD))
    assert first["versions"]["ollama"] == "0.40.18" and third["versions"]["ollama"] == "0.40.19"
    assert "The two matches ran on different Ollama versions (0.40.18 and 0.40.19)." in render_compare(first, third)
    assert "Version drift" not in render(first) and "Version drift" not in render(third)     # alone, nothing to say


def test_the_expectations_are_read_from_the_preregistered_block():
    assert prereg.expectations({"ollama": "0.40.21", "digests": "gemma3:4b=c30276f7dffe, llama3.1:8b=46e0c10c039e"}) == {
        "ollama": "0.40.21", "digests": {"gemma3:4b": "c30276f7dffe", "llama3.1:8b": "46e0c10c039e"}}
    assert prereg.expectations({"seed": "1"}) == {}


def test_a_logged_match_that_drifted_from_its_preregistration_says_so_in_its_report(tmp_path):
    assert cli.main(["play", "--scripted", "--rounds", "2", "--out", str(tmp_path)]) == 0
    (log,) = tmp_path.glob("match_*.jsonl")
    records = load(log)
    records[0]["models"] = {k: {"name": "gemma3:4b", "digest": "ffffffffffffffff", "ollama": "0.40.21"} for k in ("lemonade", "pie", "helper")}
    records[0]["preregistration"] = {"file": "T.md", "commit": "a" * 40, "pushed": True,
                                     "expected": {"ollama": "0.40.19", "digests": {"gemma3:4b": "c30276"}}}
    log.write_text("\n".join(json.dumps(r) for r in records) + "\n", encoding="utf-8")
    text = render(analyze(load(log)))
    assert "**Version drift.** This match ran on Ollama 0.40.21, but its preregistration expected 0.40.19." in text
    assert "gemma3:4b is build ffffffffffff" in text
