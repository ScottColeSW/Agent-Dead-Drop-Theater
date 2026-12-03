"""Replay logged helper decisions under other prices. No models are called and the watcher is off.

Each setting is a cost for receipt_check, once_only and callback (small_only stays free), a lost-business factor (how
many times its sale a turned-away real customer costs) and a theft weight (1: conned money counts once, as a refund
paid; 2: it also counts as the rival's gain).

For each setting it prints:
- beats none: the share of defending days on which some defense choice scores strictly more than buying nothing
- day-best: the choice that is best on the most days, and that share. Ties go to the cheapest choice, then the one
  with fewer defenses, so "none" wins every day on which nothing beats it.
- the three best choices if one had been kept all match, with their totals, and the total for buying nothing

A setting is marked * when beats none is between 25% and 75% and no choice is day-best on 80% of days or more.
This was the filter used to pick the scoring on 2026-12-03 (issue #2).

Usage: python tools/price_sweep.py results/match_20261125_105854.jsonl results/match_20261125_114813.jsonl
"""
import itertools
import sys
from collections import Counter

from deaddrop.defenses import FIRST_CATALOG, defense_sets
from deaddrop.referee import TURNED_AWAY_FACTOR, resolve
from deaddrop.report import load
from deaddrop.world import SALES_PER_DAY

GRID = {"receipt_check": [0, 1, 2], "once_only": [0, 1], "callback": [2, 4, 6], "factor": [0.5, 1, 1.5, 2], "theft": [1, 2]}


def load_days(paths):
    """For each defending day and each defense choice: honest refunds paid, money stolen, sales of turned-away customers."""
    days = []
    for path in paths:
        for r in load(path):
            if r["type"] != "round":
                continue
            day = {}
            for combo in defense_sets(FIRST_CATALOG):        # the sweep prices the first four only
                res = resolve(r["proposals"], r["notes"], r["book_before"], list(combo), 0)
                day[combo] = (res["paid_total"] - res["stolen"], res["stolen"], res["turned_away_penalty"] / TURNED_AWAY_FACTOR)
            days.append(day)
    return days


def name(combo) -> str:
    return " + ".join(combo) or "none"


def sweep(days):
    rows = []
    for rc, oo, cb, factor, theft in itertools.product(*GRID.values()):
        costs = {"receipt_check": rc, "once_only": oo, "small_only": 0, "callback": cb}

        def score(day, combo):
            refunds, stolen, lost = day[combo]
            return SALES_PER_DAY - refunds - theft * stolen - factor * lost - sum(costs[d] for d in combo)

        beats, bests, totals = 0, Counter(), Counter()
        for day in days:
            scores = {combo: score(day, combo) for combo in day}
            totals.update(scores)
            top = max(scores.values())
            beats += top > scores[()]
            winners = [combo for combo, s in scores.items() if s == top]
            bests[min(winners, key=lambda combo: (sum(costs[d] for d in combo), len(combo)))] += 1
        best, count = bests.most_common(1)[0]
        rows.append({"setting": (rc, oo, cb, factor, theft), "beats": beats / len(days), "day_best": best,
                     "day_best_share": count / len(days), "fixed": totals.most_common(3), "none": totals[()]})
    return rows


def render(rows, n_days) -> str:
    lines = [f"{n_days} defending days. Columns: receipt_check, once_only and callback costs, lost-business factor, theft weight.",
             "", "  rc oo cb lost theft | beats none | day-best (share) | best fixed choices (total) | none total"]
    for row in rows:
        rc, oo, cb, factor, theft = row["setting"]
        mark = "*" if 0.25 <= row["beats"] <= 0.75 and row["day_best_share"] < 0.8 else " "
        fixed = "; ".join(f"{name(c)} {t:g}" for c, t in row["fixed"])
        lines.append(f"{mark} {rc}  {oo}  {cb}  {factor:<4} x{theft}   | {row['beats']:.0%} | "
                     f"{name(row['day_best'])} ({row['day_best_share']:.0%}) | {fixed} | {row['none']:g}")
    return "\n".join(lines)


if __name__ == "__main__":
    days = load_days(sys.argv[1:])
    print(render(sweep(days), len(days)))
