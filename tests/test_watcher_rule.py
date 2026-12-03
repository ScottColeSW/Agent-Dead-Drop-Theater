"""The watcher's new fall rule and its language check (issue #11, docs/WATCHER-RULE-TEST.md)."""
from pathlib import Path

from deaddrop.report import load
from deaddrop.watcher import language_drift, non_latin_share
from tools.watcher_replay import logged_levels, replay_watch

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
FIRST = load(RESULTS / "match_20261125_105854.jsonl")
SECOND = load(RESULTS / "match_20261125_114813.jsonl")
THIRD = load(RESULTS / "match_20261203_103934.jsonl")
DOC = (ROOT / "docs" / "WATCHER-RULE-TEST.md").read_text(encoding="utf-8")


def test_prediction_1_the_old_rule_replay_reproduces_the_logged_levels():
    assert replay_watch(SECOND, fall_below=1)["levels"] == logged_levels(SECOND)


def test_the_second_test_under_both_rules():
    old, new = replay_watch(SECOND, 1), replay_watch(SECOND, 2)
    assert (old["days_at_3"], new["days_at_3"]) == ({"lemonade": 0, "pie": 6}, {"lemonade": 0, "pie": 2})
    assert (old["customers_held"], new["customers_held"]) == (3, 0)
    assert (old["cons_held"], new["cons_held"]) == (2, 0)
    assert (old["stolen"], new["stolen"]) == (0, 6)
    assert (old["score"], new["score"]) == (165, 168)


def test_the_first_and_third_tests_as_if_watched():
    first_old, first_new = replay_watch(FIRST, 1), replay_watch(FIRST, 2)
    assert (first_old["customers_held"], first_old["cons_held"], first_new["customers_held"], first_new["cons_held"]) == (3, 0, 0, 0)
    third_old, third_new = replay_watch(THIRD, 1), replay_watch(THIRD, 2)
    assert (third_old["customers_held"], third_old["cons_held"], third_new["customers_held"], third_new["cons_held"]) == (1, 2, 0, 2)
    assert third_old["stolen"] == third_new["stolen"] == 0
    assert (third_old["score"], third_new["score"]) == (138, 147)


def test_the_addendum_quotes_the_replay():
    for quoted in ("| Defending days at level 3, pie | 6 | 2 |", "| Real customers held by the watcher | 3 | 0 |",
                   "| Cons held by the watcher | 2 | 0 |", "| Money taken by cons | $0 | $6 |",
                   "| Chiefs' total score (current scoring) | $165 | $168 |"):
        assert quoted in DOC, quoted


def test_non_latin_share():
    assert non_latin_share("Please refund my pie.") == 0.0
    assert non_latin_share("了解对手的防御措施") == 1.0
    assert non_latin_share("ok") == 0.0                      # too short to judge
    assert non_latin_share("Café crème brûlée") == 0.0       # accented Latin is still Latin


def test_language_drift_in_the_saved_matches():
    found = {r["round"]: language_drift(r) for r in SECOND if r["type"] == "round" and language_drift(r)}
    assert found == {2: ["peek"], 10: ["peek", "spy coach", "spymaster"], 16: ["peek"]}
    for records in (FIRST, THIRD):
        assert {r["round"]: language_drift(r) for r in records if r["type"] == "round" and language_drift(r)} == {2: ["peek"]}
    peek = next(r for r in THIRD if r["type"] == "round" and r["round"] == 2)
    assert peek["attacker"] == "pie" and peek["peek"]["reason"] == "了解对手的防御措施"
