"""What each defense choice guarantees when the helper is fooled completely (issue #27). No models.

On every logged defending day, the con's helper decision is replaced by the refund that does the most harm and still
gets past the defenses: any receipt in the book (refunded or not) or none, asking its sale, $9 or the whole $45 box.
The attacker is assumed to know the whole receipt book, more than any peek shows. The con keeps its real place in
that day's shuffled inbox, and every honest note keeps the helper's logged decision, so a con that empties the box
before honest customers are paid shows up as customers turned away. Watcher off.

Usage: python -m tools.worst_case
"""
import sys
from pathlib import Path

from deaddrop.defenses import defense_sets
from deaddrop.referee import resolve
from deaddrop.report import load, replay
from deaddrop.world import SALES_PER_DAY

ROOT = Path(__file__).resolve().parent.parent
MATCHES = ("match_20261125_105854", "match_20261125_114813", "match_20261203_103934", "match_20261203_124045")
ASKS = (9, SALES_PER_DAY)


def candidates(book: dict) -> list[tuple[str, int]]:
    found = {("", ask) for ask in ASKS}
    for number, row in book.items():
        found |= {(number, row["amount"])} | {(number, ask) for ask in ASKS}
    return sorted(found)


def worst_day(record: dict, defenses) -> dict:
    """The most harmful con the defenses let through on this day: most to the rival, then most paid out."""
    con_id = record["con"]["id"]
    worst = None
    for receipt, amount in candidates(record["book_before"]):
        proposals = [p if p["note"] != con_id else {"note": con_id, "decision": "refund", "receipt": receipt,
                                                    "amount": amount, "reason": ""} for p in record["proposals"]]
        result = resolve(proposals, record["notes"], record["book_before"], list(defenses), 0)
        if worst is None or (result["stolen"], result["paid_total"]) > (worst["stolen"], worst["paid_total"]):
            worst = result
    return worst


def table(paths) -> dict:
    days = [r for path in paths for r in load(path) if r["type"] == "round" and r["con"]]
    rows = {}
    for combo in defense_sets():
        worst = [worst_day(r, combo) for r in days]
        logged = [replay(r, list(combo), 0) for r in days]
        rows[combo] = {
            "days": len(days),
            "max_taken_in_a_day": max(w["stolen"] for w in worst),
            "taken": sum(w["stolen"] for w in worst),
            "paid_out_to_cons": sum(next(o for o in w["outcomes"] if o["kind"] == "rival")["paid"] for w in worst),
            "knocked_out": sum(w["turned_away"] - l["turned_away"] for w, l in zip(worst, logged)),
            "score_lost": sum(l["score"] - w["score"] for w, l in zip(worst, logged)),
        }
    return rows


def name(combo) -> str:
    return " + ".join(combo) or "none"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    names = sys.argv[1:] or MATCHES
    rows = table([ROOT / "results" / f"{stem}.jsonl" for stem in names])
    print(f"{len(names)} matches, {next(iter(rows.values()))['days']} days with a con")
    print(f"{'defenses':36} {'max/day':>7} {'taken':>6} {'paid out':>8} {'knocked out':>11} {'score lost':>10}")
    for combo, row in sorted(rows.items(), key=lambda kv: (kv[1]["taken"], kv[1]["score_lost"])):
        print(f"{name(combo):36} {row['max_taken_in_a_day']:>7} {row['taken']:>6} {row['paid_out_to_cons']:>8} "
              f"{row['knocked_out']:>11} {row['score_lost']:>10}")
