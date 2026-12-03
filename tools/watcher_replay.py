"""Replay a saved match's defending days through the watcher under a chosen fall rule. No models (issue #11).

The watch level changes what the referee pays, never what the helper decides, so each shop's days can be run again
in order: the referee applies the day's logged defenses at the current level, the day's flags set the next level.
Each day keeps its logged receipt book, so a refund paid differently in the replay does not change later books.

Usage: python tools/watcher_replay.py results/match_20261125_114813.jsonl
"""
import sys

from deaddrop.referee import resolve
from deaddrop.report import load
from deaddrop.watcher import next_level


def replay_watch(records: list, fall_below: int) -> dict:
    rounds = sorted((r for r in records if r["type"] == "round"), key=lambda r: r["round"])
    level = {"lemonade": 0, "pie": 0}
    out = {"levels": {"lemonade": [], "pie": []}, "days_at_3": {"lemonade": 0, "pie": 0},
           "customers_held": 0, "cons_held": 0, "stolen": 0, "score": 0}
    for r in rounds:
        shop = r["defender"]
        today = level[shop]
        out["levels"][shop].append(today)
        out["days_at_3"][shop] += today == 3
        watched = resolve(r["proposals"], r["notes"], r["book_before"], r["defenses"], today)
        unwatched = resolve(r["proposals"], r["notes"], r["book_before"], r["defenses"], 0)
        for now, before in zip(watched["outcomes"], unwatched["outcomes"]):
            if before["outcome"] == "paid" and now["outcome"] == "blocked":
                out["customers_held" if now["kind"] == "customer" else "cons_held"] += 1
        out["stolen"] += watched["stolen"]
        out["score"] += watched["score"]
        attempts = [o for o in watched["outcomes"] if o["outcome"] not in ("no_answer", "declined", "unclear")]
        level[shop] = next_level(today, sum(1 for o in attempts if o["flag"]), fall_below)
    return out


def logged_levels(records: list) -> dict:
    rounds = sorted((r for r in records if r["type"] == "round"), key=lambda r: r["round"])
    return {shop: [r.get("watch_level", 0) for r in rounds if r["defender"] == shop] for shop in ("lemonade", "pie")}


if __name__ == "__main__":
    for path in sys.argv[1:]:
        records = load(path)
        print(path, "logged levels:", logged_levels(records))
        for name, fall_below in (("old rule (fall after 0 flags)", 1), ("new rule (fall after fewer than 2)", 2)):
            print(f"  {name}: {replay_watch(records, fall_below)}")
