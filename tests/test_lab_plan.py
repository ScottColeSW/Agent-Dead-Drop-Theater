"""The lab plan (docs/LAB-PLAN.md) and step 1's analysis (docs/TRADE-REPLICATION.md, issue #40)."""
import math
import statistics
from pathlib import Path

from deaddrop.match import Match
from deaddrop.models import ScriptedModel
from deaddrop.report import load, replay
from tools.trade_test import first_difference, mean_score_a_round, n_per_cell, spread, world_repeats

ROOT = Path(__file__).resolve().parent.parent
PLAN = (ROOT / "docs" / "LAB-PLAN.md").read_text(encoding="utf-8")
STEMS = ("match_20261125_105854", "match_20261125_114813", "match_20261203_103934", "match_20261203_124045",
         "match_20261203_135112")


def rounds(stem):
    return [r for r in load(ROOT / "results" / f"{stem}.jsonl") if r["type"] == "round"]


def test_the_figures_that_size_a_result():
    days = [replay(r, r["defenses"]) for stem in STEMS for r in rounds(stem)]
    sd = statistics.stdev(d["score"] for d in days)
    assert len(days) == 100 and round(sd, 2) == 14.52 and round(sd / math.sqrt(20), 2) == 3.25
    assert "about $14.50" in PLAN and "$3.25 ($14.52 / sqrt(20))" in PLAN
    for stem in STEMS:                                       # negatively correlated, day to day, for each defender
        for shop in ("lemonade", "pie"):
            x = [replay(r, r["defenses"])["score"] for r in rounds(stem) if r["defender"] == shop]
            m = statistics.mean(x)
            assert sum((x[i] - m) * (x[i + 1] - m) for i in range(len(x) - 1)) < 0, (stem, shop)
    assert round(2 * 2.8 ** 2 * 3.25 ** 2 / 3 ** 2) == 18 and math.ceil(2 * 2.8 ** 2 * 3.25 ** 2 / 5 ** 2) == 7
    landed = sum(o["outcome"] == "paid" and o["kind"] == "rival" for d in days for o in d["outcomes"])
    assert landed == 2 and "A con landed in 2 of the 100 rounds" in PLAN
    p1, p2 = 0.02, 0.10
    pbar = (p1 + p2) / 2
    n = (1.96 * math.sqrt(2 * pbar * (1 - pbar)) + 0.84 * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2 / (p2 - p1) ** 2
    assert 135 < n < 140 and math.ceil(n / 20) == 7 and "about 140 rounds a setup, about 7 matches" in PLAN


def test_the_rule_for_n():
    assert n_per_cell(3.25) == 10 and "At s = $3.25 it gives N = 10" in PLAN
    assert n_per_cell(0.5) == 5 and n_per_cell(20) == 15
    assert "| | **Total at N = 10** | **66** | **about 14 hours** |" in PLAN


def scripted(tmp_path, seed, name):
    path = tmp_path / name
    Match({k: ScriptedModel() for k in ("lemonade", "pie", "helper")}, 6, seed, path, say=lambda *_: None,
          trade_mode=True).run()
    return load(path)


def test_same_seed_matches_and_another_seed_does_not(tmp_path):
    a, b, c = scripted(tmp_path, 1, "a.jsonl"), scripted(tmp_path, 1, "b.jsonl"), scripted(tmp_path, 2, "c.jsonl")
    assert first_difference(a, b) is None and world_repeats(a, b)
    assert first_difference(a, c) is not None and not world_repeats(a, c)
    assert spread([a, c]) == statistics.stdev([mean_score_a_round(a), mean_score_a_round(c)])


def test_the_rerun_baseline():
    doc = (ROOT / "docs" / "TRADE-REPLICATION.md").read_text(encoding="utf-8")
    assert round(mean_score_a_round(load(ROOT / "results" / "match_20261203_135112.jsonl")), 2) == 18.15
    assert "against the trade test's ($18.15)" in doc
