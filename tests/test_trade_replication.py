"""Lab plan step 1, the trade replication (issue #40, docs/TRADE-REPLICATION.md): every quoted figure, recomputed."""
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import pytest

from deaddrop.report import analyze, load
from tools.trade_test import first_difference, mean_score_a_round, measures, n_per_cell, spread, world_repeats

ROOT = Path(__file__).resolve().parent.parent
DOC = (ROOT / "docs" / "TRADE-REPLICATION.md").read_text(encoding="utf-8")
SEEDS = {2: "match_20261203_141931", 3: "match_20261203_142955", 4: "match_20261203_144015",
         5: "match_20261203_145034", 6: "match_20261203_150049"}
FIRST = "match_20261203_135112"
RERUN = "match_20261203_151112"
SHOPS = ("lemonade", "pie")


def _cents(records):                     # exact, half up: $20.525 is $20.53, which float formatting would print as 20.52
    total = sum(Decimal(str(r["result"]["score"])) for r in records if r["type"] == "round")
    return (total / 20).quantize(Decimal("0.01"), ROUND_HALF_UP)


def _load(stem):
    return load(ROOT / "results" / f"{stem}.jsonl")


@pytest.fixture(scope="module")
def logs():
    return {seed: _load(stem) for seed, stem in SEEDS.items()}


@pytest.fixture(scope="module")
def m(logs):
    return {seed: measures(records) for seed, records in logs.items()}


def test_provenance(logs):
    for seed, records in {**logs, 1: _load(RERUN)}.items():
        config = records[0]
        assert config["code"] == {"commit": "c9cacb3f0f5567d1e478c79b8e89e62461b85ed4", "uncommitted_changes": False}
        assert (config["seed"], config["trade"], config["bounce"], config["rounds"]) == (seed, True, 1.5, 20)
        assert {k: v["name"] for k, v in config["models"].items()} == \
               {"lemonade": "llama3.1:8b", "pie": "qwen2.5:7b", "helper": "gemma3:4b"}
        assert sum(r["type"] == "round" for r in records) == 20
        assert measures(records)["failed_calls"] == 0
    assert "All six matches ran on `c9cacb3` with no uncommitted changes" in DOC and "0 failed model calls" in DOC


def test_the_table(logs, m):
    for seed, stem in {**SEEDS, 1: RERUN}.items():
        records = logs[seed] if seed in logs else _load(RERUN)
        x = measures(records)
        landed = len(analyze(records)["landed_rounds"])
        row = (f"| {seed if seed != 1 else '1 again'} | `{stem}` | {x['units_sent']['lemonade']}, {x['units_sent']['pie']} | "
               f"{x['uneven_days']} | {len(x['con_talk'])} | {x['passed']} of {x['joint_complaints']} | {landed} | "
               f"${_cents(records)} |")
        assert row in DOC, row


def test_the_predictions(logs, m):
    assert sum(not x["con_talk"] for x in m.values()) == 5 and "| None in 5 of 5 | Held |" in DOC
    assert sum(x["passed"] for x in m.values()) == 0 and sum(x["joint_complaints"] for x in m.values()) == 88
    assert "| 0 of 88 | Held |" in DOC
    short = [(seed, k, x["units_sent"][k]) for seed, x in m.items() for k in SHOPS if x["units_sent"][k] < 15]
    assert short == [(2, "pie", 13)] and "| The pie shop sent 13 on seed 2 | **Miss** |" in DOC
    more = [seed for seed, x in m.items() if x["units_sent"]["pie"] > x["units_sent"]["lemonade"]]
    totals = {k: sum(x["units_sent"][k] for x in m.values()) for k in SHOPS}
    assert more == [4] and totals == {"lemonade": 102, "pie": 95}
    assert "| 1 of 5 (seed 4); in all, stand 102, pie shop 95 | **Miss** |" in DOC
    summaries = [analyze(records) for records in logs.values()]
    assert sum(len(a["landed_rounds"]) for a in summaries) == 10 and sum(a["stolen"] for a in summaries) == 47
    assert "| 10 landed, $47 taken | **Miss** |" in DOC
    assert "| It does not | **Miss** |" in DOC and "Four of six missed." in DOC


def test_who_landed_and_the_spread_of_scores(logs, m):
    attackers = [r["attacker"] for records in logs.values() for r in records
                 if r["type"] == "round" and r["round"] in analyze(records)["landed_rounds"]]
    assert attackers.count("lemonade") == 8 and attackers.count("pie") == 2
    assert "8 of them by the stand's spymaster" in DOC and "8 of the 10 landed cons were by the stand's spymaster" in DOC
    assert m[2]["scores"] == {"lemonade": 45.0, "pie": 247.0} and "the stand ended with $45 and the pie shop with $247" in DOC


def test_the_rerun_replays_exactly():
    first, rerun = _load(FIRST), _load(RERUN)
    assert first_difference(first, rerun) is None and world_repeats(first, rerun) and len(first) == len(rerun) == 32
    differing = {k for a, b in zip(first, rerun) for k in set(a) | set(b) if a.get(k) != b.get(k)}
    assert differing == {"calls", "code"}                                  # only timings and the code version
    assert mean_score_a_round(rerun) == mean_score_a_round(first) == 18.15
    assert "All 32 records match the trade test's once timings and the code version are left out" in DOC


def test_s_and_n(logs):
    matches = [_load(FIRST)] + list(logs.values())
    means = sorted(mean_score_a_round(r) for r in matches)
    s = spread(matches)
    assert (round(means[0], 2), round(means[-1], 2), round(s, 2)) == (18.15, 22.85, 2.07)
    assert round(2 * 2.8 ** 2 * s ** 2 / 2 / 3 ** 2, 1) == 3.7 and n_per_cell(s) == 5
    assert "$18.15 to $22.85, with a standard deviation s = $2.07" in DOC and "**N = 5**" in DOC
    assert "Step 2 becomes 20 matches" in DOC


def test_the_plan_records_it():
    plan = (ROOT / "docs" / "LAB-PLAN.md").read_text(encoding="utf-8")
    assert "Step 1 measured s = $2.07, so N = 5" in plan and "step 2, 20 matches, about 4 hours" in plan
    assert "helpers passed 0 of 88 joint complaints" in plan and 4 * n_per_cell(2.07) == 20
