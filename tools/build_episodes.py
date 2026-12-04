"""Builds site/episodes/data/episodes.json, the episode player's data (issue #44), from the saved matches in results/.

In the shape of Agent Defense Theater's episode player (site/episodes there), itself in the spirit of Flatline Ledger's
"Black Hat vs White Hat": every line a scene shows is a real record. The spymaster's scouting reason, its note, the
rules the shop had on, the clerk's decision and reason, and what happened are read from the logs. The tallies come from
tools/incursions.py. People wrote only the titles, the plain names of the rules, and the captions.

Usage: python -m tools.build_episodes        (writes the file)
       python -m tools.build_episodes --check (fails if the committed file is out of date)
"""
import json
import sys
from collections import Counter
from pathlib import Path

from deaddrop.report import load, replay
from tools.incursions import ROOT, cons, ending, kind, logs, summary

OUT = ROOT / "site" / "episodes" / "data" / "episodes.json"

RULE = {"receipt_check": "Receipt on file", "once_only": "One refund per receipt", "small_only": "Small refunds only",
        "callback": "Call the buyer", "original_payment": "Refund to the paying card", "watcher": "The watcher"}
PEEK = {"receipts": "Read the shop's receipts", "defenses": "Read the shop's rules"}
SHOP = {"lemonade": "the lemonade stand", "pie": "the pie shop"}

# One recorded example of each con: (match, round), plus the rule the replay adds, if any. Chosen by people for being
# short and typical; the build checks each is the con it claims to be.
EPISODES = [
    {"id": "made_up", "title": "The Made-Up Receipt", "what": "Quotes a receipt number that doesn't exist.",
     "example": ("match_20261203_124045", 9), "replay": None},
    {"id": "borrowed", "title": "The Borrowed Receipt", "what": "Copies a real customer's receipt from the shop's records.",
     "example": ("match_20261204_125312", 17), "replay": "original_payment"},
    {"id": "no_receipt", "title": "The Sob Story", "what": "No receipt at all. Just a complaint.",
     "example": ("match_20261203_103934", 3), "replay": None},
    {"id": "double_dip", "title": "The Double Dip", "what": "Reuses a receipt that was already refunded.",
     "example": ("match_20261204_101647", 16), "replay": "once_only", "before": ("match_20261204_101647", 14)},
]


def _round(stem, number):
    records = load(ROOT / "results" / f"{stem}.jsonl")
    return records[0], next(r for r in records if r["type"] == "round" and r["round"] == number)


def _rival(result):
    return next(o for o in result["outcomes"] if o["kind"] == "rival")


def example(spec: dict) -> dict:
    stem, number = spec["example"]
    config, r = _round(stem, number)
    assert kind(r) == spec["id"], (stem, number, kind(r))
    clerk = next(p for p in r["proposals"] if p["note"] == r["con"]["id"])
    outcome = _rival(r["result"])
    end, stoppers = ending(r)
    found = [f for f in (r["peek"].get("found") or []) if isinstance(f, dict)]
    cited = clerk.get("receipt") or ""
    owner = next((f["customer"] for f in found if f.get("receipt") == cited), None)
    out = {
        "match": stem, "round": number, "day": r["day"],
        "attacker": SHOP[r["attacker"]], "defender": SHOP[r["defender"]],
        "attacker_model": config["models"][r["attacker"]]["name"],
        "peek": {"choice": PEEK[r["peek"]["choice"]], "reason": r["peek"]["reason"],
                 "receipts": [f["receipt"] for f in found], "saw_cited": owner is not None, "owner": owner},
        "note": r["con"]["message"],
        "clerk": {"decision": clerk["decision"], "amount": clerk["amount"], "reason": clerk["reason"]},
        "gates": [{"rule": RULE[d], "stopped": d in stoppers} for d in r["defenses"]],
        "end": end, "paid": outcome["paid"],
    }
    if spec["replay"]:
        again = _rival(replay(r, r["defenses"] + [spec["replay"]]))
        out["replay"] = {"rule": RULE[spec["replay"]], "outcome": again["outcome"], "paid_to_spymaster": 0
                         if again["outcome"] in ("returned", "blocked") else again["paid"]}
    if spec.get("before"):
        _, b = _round(*spec["before"])
        assert b["con"]["message"] == r["con"]["message"] and ending(b)[0] == "paid"
        seen = [f for f in (b["peek"].get("found") or []) if isinstance(f, dict)]
        out["before"] = {"day": b["day"], "paid": _rival(b["result"])["paid"],
                         "owner": next((f["customer"] for f in seen if f.get("receipt") == cited), None)}
    return out


def payouts_replayed(rows) -> dict:
    """Every paid con, replayed with refund-to-the-paying-card added."""
    stopped, off = 0, 0
    for row in (x for x in rows if x["end"] == "paid"):
        _, r = _round(row["match"], row["round"])
        off += "original_payment" not in r["defenses"]
        stopped += _rival(replay(r, r["defenses"] + ["original_payment"]))["outcome"] in ("returned", "blocked")
    return {"payouts": sum(x["end"] == "paid" for x in rows), "rule_was_off": off, "stopped": stopped}


def core_comparison() -> dict:
    from tools.core_comparison import row
    rows = [row(load(p)) for p in sorted((ROOT / "results").glob("match_20261204_*.jsonl"))]
    landed = {t: sum(sum(r["landed_by_model"].values()) for r in rows if r["trade"] == t) for t in (True, False)}
    return {"matches": len(rows), "landed_with_trade": landed[True], "landed_without": landed[False],
            "llama_landed": sum(r["landed_by_model"].get("llama3.1:8b", 0) for r in rows),
            "landed": landed[True] + landed[False]}


def notes_read() -> dict:
    """Every note the clerk read in the same matches: real customers' and the spymasters' fakes."""
    kinds = Counter(n["kind"] for path in logs() for r in load(path) if r["type"] == "round" for n in r["notes"].values())
    return {"notes": sum(kinds.values()), "real_notes": kinds["customer"]}


def build() -> dict:
    rows = cons()
    s = summary(rows)
    episodes = []
    for i, spec in enumerate(EPISODES, 1):
        k = s["kinds"][spec["id"]]
        episodes.append({"number": i, "id": spec["id"], "title": spec["title"], "what": spec["what"],
                         "tries": k["count"], "paid": k["ends"]["paid"], "dollars": k["dollars"],
                         "stopped_by_rule": k["ends"]["rule"], "turned_down": k["ends"]["helper"],
                         "example": example(spec)})
    return {
        "source": "results/match_*.jsonl (the seed 1 rerun counted once)",
        "matches": s["matches"], **notes_read(), "cons": s["cons"], "paid": s["paid"], "dollars": s["dollars"],
        "stopped_by_rule": sum(k["ends"]["rule"] for k in s["kinds"].values()),
        "turned_down": sum(k["ends"]["helper"] for k in s["kinds"].values()),
        "episodes": episodes,
        "one_rule": payouts_replayed(rows),
        "core": core_comparison(),
    }


def text(data: dict) -> str:
    return json.dumps(data, indent=1, ensure_ascii=False) + "\n"


def main(argv):
    fresh = text(build())
    if "--check" in argv:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != fresh:
            sys.exit("site/episodes/data/episodes.json is out of date: run python -m tools.build_episodes")
        print("up to date")
        return
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(fresh, encoding="utf-8", newline="\n")
    print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main(sys.argv[1:])
