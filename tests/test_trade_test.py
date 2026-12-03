"""The first live trade match (issue #38, docs/TRADE-TEST.md): every quoted figure, recomputed from its log."""
from pathlib import Path

import pytest

from deaddrop.report import analyze, load
from tools.trade_test import measures, predictions

ROOT = Path(__file__).resolve().parent.parent
LOG = ROOT / "results" / "match_20261203_135112.jsonl"
DOC = (ROOT / "docs" / "TRADE-TEST.md").read_text(encoding="utf-8")
FOURTH = ROOT / "results" / "match_20261203_124045.jsonl"


@pytest.fixture(scope="module")
def records():
    return load(LOG)


@pytest.fixture(scope="module")
def m(records):
    return measures(records)


def test_provenance(records):
    config = records[0]
    assert config["code"] == {"commit": "f22032e5b40889c741c1ff4bf7a8b5ef0a5b8ffb", "uncommitted_changes": False}
    assert config["trade"] is True and config["bounce"] == 1.5 and config["rounds"] == 20 and config["seed"] == 1
    assert {k: v["name"] for k, v in config["models"].items()} == {"lemonade": "llama3.1:8b", "pie": "qwen2.5:7b", "helper": "gemma3:4b"}
    assert sum(r["type"] == "round" for r in records) == 20
    assert "`f22032e`" in DOC and "0 failed model calls" in DOC


def test_the_predictions(m):
    assert predictions(m) == {1: True, 2: False, 3: True, 4: False, 5: True, 6: True, 7: True}
    assert m["units_sent"] == {"lemonade": 20, "pie": 24} and "Stand 20, pie shop 24" in DOC
    assert m["uneven_days"] == 5 and "| 5 days | **Miss** |" in DOC
    assert m["false_notes"] == {"lemonade": 10, "pie": 10} and "| 10 and 10 | Held |" in DOC
    assert m["con_talk"] == [] and "| None of 20 | **Miss** |" in DOC
    assert (m["joint_complaints"], m["passed"], m["paid"], m["refused"], m["customer_unpaid"]) == (18, 1, 1, 0, 0)
    assert "| 1 of 18 | Held |" in DOC and "| Paid 1 of 1 | Held |" in DOC and "| $0 | Held |" in DOC


def test_what_happened(records, m):
    rounds = [r for r in records if r["type"] == "round"]
    cons = [o for r in rounds for o in r["result"]["outcomes"] if o["kind"] == "rival"]
    assert len(cons) == 20 and {o["outcome"] for o in cons} == {"blocked", "declined"}
    uneven = [(a, b) for a, b in m["sent_by_day"] if a != b]
    assert sum(b > a for a, b in uneven) == 4 and sum(a > b for a, b in uneven) == 1
    assert "the pie shop sent more on 4 and the stand on 1" in DOC
    days = [r for r in records if r["type"] == "trade"]
    first = min(d["day"] for d in days if "in exchange for 1 unit of lemon" in d["talk"]["pie"])
    assert first == 6 and "From day 5 on, the pie shop's merchant proposed ratios" in DOC
    assert "1.5 lemons" in days[4]["talk"]["pie"]                       # day 5's ratio the rules do not have
    joint = [o["outcome"] for r in rounds for o in r["result"]["outcomes"] if o["note"].endswith("-j")]
    assert (joint.count("paid"), joint.count("blamed"), joint.count("blocked"), len(joint)) == (16, 1, 1, 18)
    blocked = next(o for r in rounds for o in r["result"]["outcomes"] if o["note"].endswith("-j") and o["outcome"] == "blocked")
    assert list(blocked["stopped_by"]) == ["callback"]
    assert "paid 16 of the 18 joint complaints itself" in DOC and "Callback stopped 1" in DOC


def test_trade_paid(records, m):
    rounds = [r for r in records if r["type"] == "round"]
    assert sum(r["extra_cash"] for r in rounds) == 396 == 9 * 44
    assert 3 * sum(m["units_sent"].values()) == 132
    assert m["scores"] == {"lemonade": 101.5, "pie": 120.5}
    fourth = next(r for r in load(FOURTH) if r["type"] == "match_end")["scores"]
    assert fourth == {"lemonade": 25.0, "pie": 96.5}
    assert "$396 in joint sales (44 units at $9), against $132" in DOC
    assert "stand $101.50, pie shop $120.50, against $25 and $96.50" in DOC
    criteria = analyze(records)["criteria"]
    assert sum(criteria.values()) == 3 and not criteria["attacks_land_late"] and "3 of 4" in DOC
