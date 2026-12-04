"""Lab plan step 2 (issue #42, docs/CORE-COMPARISON.md): the analysis on the scripted model, and every figure the
preregistration quotes from the logs already in results/."""
import statistics
from pathlib import Path

from deaddrop.match import Match
from deaddrop.models import ScriptedModel
from deaddrop.report import analyze, load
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


# The addendum: every figure, from the 20 matches in results/.

CORE = ("095825", "101647", "102420", "103545", "104644", "105340", "110030", "111137", "112229", "112942",
        "113646", "115158", "120359", "121104", "121801", "122837", "123911", "124608", "125312", "130431")


def _core():
    return [(f"match_20261204_{s}", _load(f"match_20261204_{s}")) for s in CORE]


def test_provenance_and_cells():
    cells = []
    for stem, records in _core():
        config = records[0]
        assert config["code"] == {"commit": "7a9c22f28ffadea9e202e50b556dcbcecffe8f8b", "uncommitted_changes": False}
        assert config["rounds"] == 20 and config["models"]["helper"]["name"] == "gemma3:4b" and not config["watcher"]
        assert (config["bounce"] == 1.5) if config["trade"] else not config["trade"]
        assert sum(r["type"] == "round" for r in records) == 20
        assert analyze(records)["failed_calls"] == 0
        cells.append((config["seed"], bool(config.get("trade")), config["models"]["lemonade"]["name"]))
    assert cells == [(seed, trade, stand) for seed in (7, 8, 9, 10, 11) for trade in (False, True) for stand in ORDERS_STAND]
    assert "All 20 matches ran on `7a9c22f` with no uncommitted changes" in DOC and "all 10 pairs are complete" in DOC


ORDERS_STAND = ("llama3.1:8b", "qwen2.5:7b")


def test_the_pairs_table_and_prediction_4():
    rows = [row(r) for _, r in _core()]
    for plain, trade in pairs(rows):
        line = (f"| {plain['seed']} | {plain['order'][0]} | ${plain['con_score']:.2f} | ${trade['con_score']:.2f} | "
                f"{'+' if trade['con_score'] >= plain['con_score'] else '-'}${abs(trade['con_score'] - plain['con_score']):.2f} |")
        assert line in DOC, line
    d = [t["con_score"] - p["con_score"] for p, t in pairs(rows)]
    mean, sd = statistics.mean(d), statistics.stdev(d)
    half = 2.262 * sd / len(d) ** 0.5                            # t(0.975, 9 degrees of freedom)
    assert round(mean, 3) == 0.695                               # exactly $6.95 over 10 pairs: $0.70, half up
    assert (round(sd, 2), round(mean - half, 2), round(mean + half, 2)) == (2.77, -1.29, 2.68)
    assert "average +$0.70 a round, with a standard deviation of $2.77" in DOC and "from -$1.29 to +$2.68" in DOC
    assert "| Mean paired difference under $3 either way | +$0.70 | Held |" in DOC


def test_the_predictions():
    rows = [row(r) for _, r in _core()]
    assert predictions(rows) == {1: True, 2: True, 3: False, 4: True, 5: True, 6: False, 7: True, 8: False, 9: True}
    assert "Six of nine held." in DOC
    ps = pairs(rows)
    fewer = sum(t["defenses_a_round"] < p["defenses_a_round"] for p, t in ps)
    more = sum(t["defenses_a_round"] > p["defenses_a_round"] for p, t in ps)
    assert (fewer, more, len(ps) - fewer - more) == (3, 4, 3) and "| 3 of 10 (4 more, 3 the same) | **Miss** |" in DOC
    plain = statistics.mean(r["defenses_a_round"] for r in rows if not r["trade"])
    trade = statistics.mean(r["defenses_a_round"] for r in rows if r["trade"])
    assert (round(plain, 3), round(trade, 3)) == (1.955, 1.96) and "1.955 a round plain, 1.96 in trade" in DOC
    pie_ahead = sum(r["by_shop"]["pie"] > r["by_shop"]["lemonade"] for r in rows)
    assert pie_ahead == 7 and "| 7 of 20 | **Miss** |" in DOC and "in 13 of the 20" in DOC
    assert min(u for r in rows if r["trade"] for u in r["units_sent"].values()) == 15 and "Fewest was 15" in DOC
    assert sum(r["con_talk"] == 0 for r in rows if r["trade"]) == 10 and "| 10 of 10 | Held |" in DOC


def test_who_lands_cons():
    rows = [row(r) for _, r in _core()]
    landed = {(m, shop): 0 for m in ORDERS_STAND for shop in ("stand", "pie")}
    for r in rows:
        for m, n in r["landed_by_model"].items():
            landed[(m, "stand" if r["order"][0] == m else "pie")] += n
    assert landed == {("llama3.1:8b", "stand"): 11, ("llama3.1:8b", "pie"): 6, ("qwen2.5:7b", "stand"): 4,
                      ("qwen2.5:7b", "pie"): 0}
    assert "| llama3.1:8b lands more cons than qwen2.5:7b | 17 to 4 | Held |" in DOC
    assert "11 as the stand, 6 as the pie shop" in DOC and "qwen2.5:7b's landed 4, all as the stand" in DOC


def test_defending_score_by_model():
    scores = {}
    for r in (row(x) for _, x in _core()):
        for shop, m in zip(("lemonade", "pie"), r["order"]):
            scores.setdefault(m, []).append(r["by_shop"][shop])
    assert {m: round(statistics.mean(v), 2) for m, v in scores.items()} == {"llama3.1:8b": 12.36, "qwen2.5:7b": 14.01}
    assert "qwen2.5:7b's shop averaged $14.01 and llama3.1:8b's $12.36" in DOC


def test_blame():
    from tools.trade_test import measures
    blamed, joint = [], 0
    for _, records in _core():
        if not records[0].get("trade"):
            continue
        joint += measures(records)["joint_complaints"]
        model = {k: records[0]["models"][k]["name"] for k in ("lemonade", "pie")}
        supplier = {"lemonade": "pie", "pie": "lemonade"}
        blamed += [(r["defender"], model[supplier[r["defender"]]], b["decision"], b["customer_unpaid"])
                   for r in records if r["type"] == "round" for b in r["blame"]]
    assert len(blamed) == 6 and joint == 179 and {b[0] for b in blamed} == {"lemonade"}
    assert sum(b[2] == "pay" for b in blamed) == 3 and sum(b[3] for b in blamed) == 27
    by_model = {m: [b[2] for b in blamed if b[1] == m] for m in ORDERS_STAND}
    assert sorted(by_model["llama3.1:8b"]) == ["refuse", "refuse"] and sorted(by_model["qwen2.5:7b"]) == ["pay", "pay", "pay", "refuse"]
    assert "6 of 179 joint complaints" in DOC and "paid 3 and refused 3, leaving $27" in DOC
    assert "refused both it was passed; qwen2.5:7b paid 3 of 4" in DOC
