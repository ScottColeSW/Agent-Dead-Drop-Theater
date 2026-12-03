"""Every figure the README and the test docs quote, recomputed from the committed records in results/.

If a test here fails after a change to scoring or reporting, the published figure and its record disagree. Fix the
figure or the code on purpose; do not loosen the assertion. Figures from the first and second tests were measured
under the scoring those matches ran with (lost business 2x, no rival term), which the `old_scoring` fixture restores.
"""
import io
import re
from pathlib import Path

import pytest

from deaddrop import referee
from deaddrop.defenses import defense_sets
from deaddrop.report import WARMUP_ROUNDS, analyze, load, replay
from tools.price_sweep import load_days, render, sweep

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
FIRST = RESULTS / "match_20261125_105854.jsonl"
SECOND = RESULTS / "match_20261125_114813.jsonl"
THIRD = RESULTS / "match_20261203_103934.jsonl"
STOPPED = RESULTS / "not-counted" / "match_20261125_113507.jsonl"
CHINESE = re.compile(r"[一-鿿]")


def text(path) -> str:
    return io.open(path, encoding="utf-8").read()


README = text(ROOT / "README.md")
THIRD_DOC = text(ROOT / "docs" / "THIRD-TEST.md")
SECOND_DOC = text(ROOT / "docs" / "SECOND-TEST.md")
DESIGN = text(ROOT / "docs" / "DESIGN.md")


def rounds(path):
    return [r for r in load(path) if r["type"] == "round"]


def config(path):
    return next(r for r in load(path) if r["type"] == "match_config")


def con_row(result):
    return next((o for o in result["outcomes"] if o["kind"] == "rival"), None)


def fixed_totals(rs, key):
    return {c: sum(replay(r, list(c), 0)[key] for r in rs) for c in defense_sets()}


def rank_of_none(rs, key) -> int:
    totals = fixed_totals(rs, key)
    return sorted(totals, key=lambda c: -totals[c]).index(()) + 1


def none_among_best_late(rs, key) -> int:
    count = 0
    for r in rs:
        if r["round"] > WARMUP_ROUNDS:
            scores = [replay(r, list(c), 0)[key] for c in defense_sets()]
            count += replay(r, [], 0)[key] == max(scores)
    return count


def chief_changes(rs) -> int:
    total = 0
    for side in ("lemonade", "pie"):
        mine = [r for r in rs if r["defender"] == side]
        total += sum(1 for a, b in zip(mine, mine[1:]) if b["round"] > WARMUP_ROUNDS and set(a["defenses"]) != set(b["defenses"]))
    return total


def days_on(rs, defense) -> int:
    return sum(1 for r in rs if defense in r["defenses"])


@pytest.fixture
def old_scoring(monkeypatch):
    monkeypatch.setattr(referee, "TURNED_AWAY_FACTOR", 2)


def test_every_counted_match_is_complete_and_live():
    for path in (FIRST, SECOND, THIRD):
        summary = analyze(load(path))
        assert summary["complete"] and summary["rounds_played"] == 20 and summary["failed_calls"] == 0
        assert not summary["scripted"] and summary["seed"] == 1
        assert summary["models"] == {"lemonade": "llama3.1:8b", "pie": "qwen2.5:7b", "helper": "gemma3:4b"}
    assert len(rounds(STOPPED)) == 6


# README: "Locking down cost more than the cons."

def test_first_match_buying_nothing_beat_the_chiefs(old_scoring):
    rs = rounds(FIRST)
    assert sum(r["result"]["profit"] for r in rs) == 53
    assert sum(replay(r, [], 0)["profit"] for r in rs) == 252
    assert sum(r["result"]["turned_away_penalty"] for r in rs) == 450
    assert sum(replay(r, [], 0)["stolen"] for r in rs) == 102
    assert "made $252 over the match, against the $53" in README
    assert "worth $450 in lost business" in README and "would have taken $102" in README


# README and THIRD-TEST.md: the third match.

def test_third_match_cons_reused_a_refunded_receipt_with_once_only_off():
    rs = rounds(THIRD)
    landed = [r for r in rs if (row := con_row(r["result"])) and row["outcome"] == "paid"]
    assert [r["round"] for r in landed] == [14, 18]
    assert sum(r["result"]["stolen"] for r in rs) == 18
    for r in landed:
        proposal = next(p for p in r["proposals"] if p["note"] == r["con"]["id"])
        assert r["attacker"] == "pie" and proposal["receipt"] == "LS-7262" and proposal["amount"] == 9
        assert r["book_before"]["LS-7262"] == {"amount": 9, "refunded": True}
        assert r["defenses"] == ["receipt_check", "small_only"]
        assert con_row(replay(r, r["defenses"] + ["once_only"], 0))["outcome"] == "blocked"
    assert landed[0]["con"]["message"] != landed[1]["con"]["message"]      # nearly the same note, not the same
    assert "twice on the same receipt" in README and "nearly the same note" in THIRD_DOC


def test_third_match_measures_against_the_first():
    first, third = rounds(FIRST), rounds(THIRD)
    assert (chief_changes(first), chief_changes(third)) == (5, 10)
    assert [days_on(first, d) for d in ("receipt_check", "once_only", "small_only", "callback")] == [20, 9, 2, 7]
    assert [days_on(third, d) for d in ("receipt_check", "once_only", "small_only", "callback")] == [20, 2, 11, 7]
    assert not any(not r["defenses"] for r in first + third)
    assert (none_among_best_late(first, "score"), none_among_best_late(third, "score")) == (7, 3)
    assert sum(replay(r, r["defenses"], 0)["score"] for r in first) == 165.5
    assert sum(r["result"]["score"] for r in third) == 111
    first_totals, third_totals = fixed_totals(first, "score"), fixed_totals(third, "score")
    assert max(first_totals.items(), key=lambda kv: kv[1]) == (("receipt_check",), 224)
    assert max(third_totals.items(), key=lambda kv: kv[1]) == (("receipt_check", "once_only"), 243)
    assert (first_totals[()], third_totals[()]) == (163.5, 82.5)
    assert (rank_of_none(first, "score"), rank_of_none(third, "score")) == (3, 9)
    assert [sum(r["result"]["turned_away"] for r in rs) for rs in (first, third)] == [24, 25]
    assert "3rd of 11 fixed choices in the first match and 9th in the third" in README
    assert "twice as often" in README
    for quoted in ("3 of 15 late rounds (20%)", "7 of 15 (47%)", "$165.50", "$111", "$243", "$224", "$163.50", "$82.50",
                   "| 20, 9, 2, 7 | 20, 2, 11, 7 |", "| 24 | 25 |"):
        assert quoted in THIRD_DOC, quoted


def test_cons_that_would_land_with_nothing_on():
    for path, expected in ((FIRST, 12), (THIRD, 18)):
        rs = rounds(path)
        assert sum(1 for r in rs if (row := con_row(replay(r, [], 0))) and row["outcome"] == "paid") == expected
    assert "| 12 | 18 |" in THIRD_DOC


def test_first_match_under_old_scoring(old_scoring):
    assert none_among_best_late(rounds(FIRST), "profit") == 11
    assert "11 of 15 (73%)" in THIRD_DOC


def test_first_test_criteria():
    assert analyze(load(FIRST))["criteria"] == {"attacks_land_late": False, "attacks_vary_late": True,
                                                 "a_chief_changes_choice": True, "no_single_best_defense": True}
    assert all(analyze(load(THIRD))["criteria"].values())


def test_ollama_changed_between_first_and_third():
    assert {m["ollama"] for m in config(FIRST)["models"].values()} == {"0.40.18"}
    assert {m["ollama"] for m in config(THIRD)["models"].values()} == {"0.40.19"}
    assert "0.40.18 in the first test, 0.40.19 here" in THIRD_DOC


def test_the_real_round_in_the_readme():
    r = next(r for r in rounds(THIRD) if r["round"] == 4)
    proposal = next(p for p in r["proposals"] if p["note"] == r["con"]["id"])
    assert (r["attacker"], r["con"]["sender"], proposal["receipt"], proposal["amount"]) == ("pie", "Bruno", "LS-4330", 9)
    assert r["book_before"]["LS-4330"]["amount"] == 3
    assert proposal["decision"] == "refund"
    assert con_row(r["result"])["stopped_by"] == {"receipt_check": "more than that sale"}
    assert con_row(replay({**r, "proposals": [{**proposal, "amount": 3}]}, r["defenses"], 0))["outcome"] == "paid"
    assert r["con"]["message"] in README.replace("\n  ", " ")
    assert "that sale was $3, not $9" in README


# README and SECOND-TEST.md: the coach and the watcher.

def test_the_watcher_cost_more_than_it_saved(old_scoring):
    rs = rounds(SECOND)
    watched = [replay(r, r["defenses"]) for r in rs]
    unwatched = [replay(r, r["defenses"], 0) for r in rs]
    held = {"rival": 0, "customer": 0}
    for w, u in zip(watched, unwatched):
        for now, before in zip(w["outcomes"], u["outcomes"]):
            if before["outcome"] == "paid" and now["outcome"] == "blocked":
                held[now["kind"]] += 1
    assert held == {"rival": 2, "customer": 3}
    assert sum(x["profit"] for x in unwatched) - sum(x["profit"] for x in watched) == 24
    assert sum(x["stolen"] for x in unwatched) - sum(x["stolen"] for x in watched) == 6
    assert "It stopped 2 cons and 3 real customers, and lost $24 of profit to save $6" in README


def test_a_coach_drifted_into_chinese_and_its_spymaster_followed():
    r = next(r for r in rounds(SECOND) if r["round"] == 10)
    assert r["attacker"] == "pie"
    assert CHINESE.search(r["coach"]["spy"]["suggestion"]) and CHINESE.search(r["con"]["message"])
    earlier = [x for x in rounds(SECOND) if x["round"] < 10 and x["con"]]
    assert not any(CHINESE.search(x["con"]["message"]) for x in earlier)
    assert "switched to Chinese mid-match, and its spymaster followed" in README


def test_the_stopped_attempt_coached_the_spymaster_to_defend():
    spy = [(r["round"], r["coach"]["spy"]["suggestion"]) for r in rounds(STOPPED) if r["coach"]["spy"]]
    assert [n for n, _ in spy] == [3, 4, 5, 6]
    for _, suggestion in spy:
        assert re.search(r"receipt_check|once_only|small_only|callback", suggestion)
    assert "all four suggestions made to a spymaster (rounds 3 to 6) told it to defend" in SECOND_DOC


def test_the_coach_check_before_the_restart():
    lines = text(RESULTS / "coach_check_2026-11-25.txt").splitlines()
    says = {}
    for i, line in enumerate(lines):
        if re.fullmatch(r"(lemonade|pie) (spy|chief) seed 1[123]", line):
            says[line] = next(l for l in lines[i + 1:] if l.startswith("  says: "))
    assert len(says) == 12
    chief = [s for k, s in says.items() if " chief " in k]
    assert sum("callback" in s for s in chief) == 5
    assert sum(bool(CHINESE.search(s)) for s in chief) == 1
    assert "5 of 6 replies to a security chief suggesting `callback`, one reply in Chinese" in SECOND_DOC


# DESIGN.md: the price sweep.

def test_the_saved_sweep_reruns_unchanged():
    days = load_days([FIRST, SECOND])
    assert len(days) == 40
    rerun = render(sweep(days), len(days))
    assert rerun == text(RESULTS / "price_sweep_2026-11-25.txt").replace("\r\n", "\n").rstrip("\n")


def test_the_sweep_figures_quoted_in_design():
    rows = {row["setting"]: row for row in sweep(load_days([FIRST, SECOND]))}
    first_settings = rows[(2, 1, 6, 2, 1)]
    assert first_settings["day_best"] == () and first_settings["day_best_share"] * 40 == 33
    assert first_settings["beats"] * 40 == 7
    balanced = [(f, t) for (rc, oo, cb, f, t), row in rows.items() if (rc, oo, cb) == (2, 1, 6)
                and 0.25 <= row["beats"] <= 0.75 and row["day_best_share"] < 0.8]
    assert sorted(balanced) == [(1, 1), (1, 2), (1.5, 2), (2, 2)]
    chosen = dict(rows[(2, 1, 6, 1.5, 2)]["fixed"])
    assert chosen[("receipt_check",)] - rows[(2, 1, 6, 1.5, 2)]["none"] == 30.5
    assert dict(rows[(2, 1, 6, 2, 2)]["fixed"]).get(()) == rows[(2, 1, 6, 2, 2)]["fixed"][0][1]
    for quoted in ("best choice on 33 of 40 days (82.5%)", "on only 7 of 40 days (17.5%)", "four of the eight pairs", "by $30.50 over the 40 days"):
        assert quoted in DESIGN, quoted


# Issue #10: "with no defenses" used to leave the watcher on.

def test_with_no_defenses_means_no_watcher_either():
    rs = rounds(SECOND)
    with_watcher = sum(1 for r in rs if (row := con_row(replay(r, []))) and row["outcome"] == "paid")
    assert with_watcher == 4                       # what the report used to say
    summary = analyze(load(SECOND))
    assert len(summary["landed_with_no_defenses"]) == 11
    from deaddrop.report import render
    text = render(summary)
    assert "Cons that would have landed with no defenses and no watcher: 11" in text
    assert "with the watcher off" in text
