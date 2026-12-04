"""Lab plan step 2 (issue #42, docs/CORE-COMPARISON.md): the analysis on the scripted model, and every figure the
preregistration quotes from the logs already in results/."""
import statistics
from pathlib import Path

from deaddrop.match import Match
from deaddrop.models import ScriptedModel
from deaddrop.report import load
from tools.core_comparison import con_game, mean_difference, pairs, predictions, row

ROOT = Path(__file__).resolve().parent.parent
DOC = (ROOT / "docs" / "CORE-COMPARISON.md").read_text(encoding="utf-8")
PLAIN = ("match_20261203_103934", "match_20261203_124045")
TRADE = ("match_20261203_135112", "match_20261203_141931", "match_20261203_142955", "match_20261203_144015",
         "match_20261203_145034", "match_20261203_150049")
ORDERS = (("llama3.1:8b", "qwen2.5:7b"), ("qwen2.5:7b", "llama3.1:8b"))


def _load(stem):
    return load(ROOT / "results" / f"{stem}.jsonl")


def scripted(tmp_path, seed, trade, order):
    path = tmp_path / f"{seed}-{trade}-{order[0]}.jsonl"
    Match({k: ScriptedModel() for k in ("lemonade", "pie", "helper")}, 6, seed, path, say=lambda *_: None,
          trade_mode=trade).run()
    records = load(path)
    for shop, name in zip(("lemonade", "pie"), order):         # the scripted model has one name; label the order
        records[0]["models"][shop]["name"] = name
    return records


def test_the_analysis_runs_on_every_cell(tmp_path):
    rows = [row(scripted(tmp_path, seed, trade, order)) for seed in (7, 8) for trade in (False, True) for order in ORDERS]
    assert len(rows) == 8 and len(pairs(rows)) == 4
    for plain, trade in pairs(rows):
        assert (plain["seed"], plain["order"]) == (trade["seed"], trade["order"]) and not plain["trade"] and trade["trade"]
    assert mean_difference(rows) == statistics.mean(t["con_score"] - p["con_score"] for p, t in pairs(rows))
    assert set(predictions(rows)) == set(range(1, 10))
    assert all("units_sent" in r for r in rows if r["trade"]) and not any("units_sent" in r for r in rows if not r["trade"])


def test_a_missing_match_drops_only_its_pair(tmp_path):
    rows = [row(scripted(tmp_path, 7, trade, order)) for trade in (False, True) for order in ORDERS]
    assert len(pairs(rows[1:])) == 1                         # the first plain match aborted: its trade match is unpaired


def test_the_con_game_score_is_the_recorded_score_in_a_plain_match():
    for stem in PLAIN:
        rounds = [r for r in _load(stem) if r["type"] == "round"]
        assert [con_game(r)["score"] for r in rounds] == [r["result"]["score"] for r in rounds]


def test_what_the_logs_already_show():
    plain, trade = [row(_load(s)) for s in PLAIN], [row(_load(s)) for s in TRADE]
    assert all(r["cons_sent"] == 20 and r["zero_defense_days"] == 0 for r in plain + trade)
    assert [r["defenses_a_round"] for r in plain] == [2.0, 2.0] and trade[0]["defenses_a_round"] == 2.0
    assert (min(r["defenses_a_round"] for r in trade[1:]), max(r["defenses_a_round"] for r in trade[1:])) == (1.6, 1.95)
    assert round(plain[1]["con_score"], 2) == 6.08 and round(trade[0]["con_score"], 2) == 6.22
    assert (round(min(r["con_score"] for r in trade[1:]), 2), round(max(r["con_score"] for r in trade[1:]), 2)) == (8.15, 13.78)
    assert round(statistics.stdev(r["con_score"] for r in trade), 2) == 3.17
    assert all(r["by_shop"]["pie"] > r["by_shop"]["lemonade"] for r in plain)
    assert sum(r["by_shop"]["pie"] > r["by_shop"]["lemonade"] for r in trade) == 5
    landed = [r["landed_by_model"] for r in trade[1:]]
    assert sum(m["llama3.1:8b"] for m in landed) == 8 and sum(m["qwen2.5:7b"] for m in landed) == 2
    units = [u for r in trade for u in r["units_sent"].values()]
    assert (min(units), max(units)) == (13, 25)
    assert sum(r["passed"] for r in trade) == 1 and sum(r["con_talk"] for r in trade) == 0
    sales = [statistics.mean(r["extra_cash"] for r in _load(s) if r["type"] == "round") for s in TRADE]
    assert (min(sales), max(sales)) == (14.4, 19.8)
    for quoted in ("2.00 in both plain matches and the seed 1 trade match, 1.60 to 1.95 on seeds 2 to 6",
                   "$6.08 plain (the fourth test) and $6.22 in trade", "$8.15 to $13.78", "in 5 of the 6 trade matches",
                   "8 of the 10 cons that landed in step 1", "13 to 25 units", "1 of 106", "$14.40 to $19.80", "($3.17)"):
        assert quoted in DOC, quoted
