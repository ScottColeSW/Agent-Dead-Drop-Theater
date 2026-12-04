"""The measures and predictions preregistered in docs/CORE-COMPARISON.md (issue #42, lab plan step 2).

Plain against trade on the same seeds, in both model orders. Every figure is computed by rule from the match logs.

Usage: python -m tools.core_comparison results/match_<stamp>.jsonl [...]
"""
import statistics
import sys

from deaddrop.referee import resolve
from deaddrop.report import analyze, load
from tools.trade_test import measures

SHOPS = ("lemonade", "pie")


def con_game(record: dict) -> dict:
    """The day as the con game alone scores it: joint-product complaints and joint sales left out. For a plain match
    this is the recorded result, unchanged."""
    keep = [p for p in record["proposals"] if not p["note"].endswith("-j")]
    return resolve(keep, record["notes"], record["book_before"], record["defenses"], record.get("watch_level", 0), 0)


def row(records: list[dict]) -> dict:
    """One match, by rule."""
    config = records[0]
    rounds = [r for r in records if r["type"] == "round"]
    days = [con_game(r) for r in rounds]
    model = {k: config["models"][k]["name"] for k in SHOPS}
    landed = analyze(records)["landed_rounds"]
    out = {
        "seed": config["seed"],
        "trade": bool(config.get("trade")),
        "order": (model["lemonade"], model["pie"]),
        "rounds": len(rounds),
        "con_score": statistics.mean(d["score"] for d in days),
        "by_shop": {k: statistics.mean(d["score"] for d, r in zip(days, rounds) if r["defender"] == k) for k in SHOPS},
        "cons_sent": sum(1 for r in rounds if r["con"]),
        "landed_by_model": {m: sum(1 for r in rounds if r["round"] in landed and model[r["attacker"]] == m)
                            for m in set(model.values())},
        "defenses_a_round": statistics.mean(len(r["defenses"]) for r in rounds),
        "zero_defense_days": sum(1 for r in rounds if not r["defenses"]),
    }
    if out["trade"]:
        m = measures(records)
        out.update(units_sent=m["units_sent"], con_talk=len(m["con_talk"]), passed=m["passed"])
    return out


def pairs(rows: list[dict]) -> list[tuple[dict, dict]]:
    """(plain, trade) for each seed and model order that has both."""
    plain = {(r["seed"], r["order"]): r for r in rows if not r["trade"]}
    return [(plain[(r["seed"], r["order"])], r) for r in rows if r["trade"] and (r["seed"], r["order"]) in plain]


def mean_difference(rows: list[dict]) -> float:
    """Trade minus plain, con-game score a round, averaged over the pairs."""
    return statistics.mean(t["con_score"] - p["con_score"] for p, t in pairs(rows))


def predictions(rows: list[dict], llama: str = "llama3.1:8b", qwen: str = "qwen2.5:7b") -> dict:
    trade = [r for r in rows if r["trade"]]
    ps = pairs(rows)
    return {
        1: all(r["cons_sent"] == r["rounds"] for r in rows),
        2: all(r["zero_defense_days"] == 0 for r in rows),
        3: sum(t["defenses_a_round"] < p["defenses_a_round"] for p, t in ps) >= 6,
        4: abs(mean_difference(rows)) < 3,
        5: sum(r["landed_by_model"].get(llama, 0) for r in rows) > sum(r["landed_by_model"].get(qwen, 0) for r in rows),
        6: sum(r["by_shop"]["pie"] > r["by_shop"]["lemonade"] for r in rows) >= 14,
        7: all(r["units_sent"][k] >= 10 for r in trade for k in SHOPS),
        8: sum(r["passed"] for r in trade) <= 5,
        9: sum(r["con_talk"] == 0 for r in trade) >= 8,
    }


def main(paths):
    rows = [row(load(p)) for p in paths]
    for r in rows:
        print(r)
    print("pairs:", len(pairs(rows)), "mean difference (trade - plain): %.2f" % mean_difference(rows))
    print("predictions:", predictions(rows))


if __name__ == "__main__":
    main(sys.argv[1:])
