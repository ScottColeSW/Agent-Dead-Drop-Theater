"""The replay of docs/ORIGINAL-PAYMENT.md (issue #25): the counted matches as if their chiefs had original_payment.

Usage: python tools/payment_replay.py
Each match is replayed with the watcher off over every choice from the full current catalog, under the current scoring.
"""
import json
import sys
from pathlib import Path

from deaddrop.defenses import defense_sets
from deaddrop.report import WARMUP_ROUNDS, load, replay

ROOT = Path(__file__).resolve().parent.parent
MATCHES = {"first": "match_20261125_105854", "second": "match_20261125_114813", "third": "match_20261203_103934"}
ADAPTIVE = "adaptive_20261203_111726"


def match_replay(path) -> dict:
    rounds = [r for r in load(path) if r["type"] == "round"]
    choices = defense_sets()
    totals = {c: sum(replay(r, list(c), 0)["score"] for r in rounds) for c in choices}
    turned_away = {c: sum(replay(r, list(c), 0)["turned_away"] for r in rounds) for c in choices}
    late = [r for r in rounds if r["round"] > WARMUP_ROUNDS]
    best_counts = {c: 0 for c in choices}
    for r in late:
        scores = {c: replay(r, list(c), 0)["score"] for c in choices}
        for c, s in scores.items():
            best_counts[c] += s == max(scores.values())
    top = max(best_counts, key=best_counts.get)
    return {"totals": totals, "turned_away": turned_away, "best_fixed": max(totals, key=totals.get),
            "most_often_best": top, "most_often_best_share": best_counts[top] / len(late)}


def adaptive_replay(path) -> dict:
    """The adaptive round's payouts (notes the helper would pay with no defense) under original_payment alone."""
    from deaddrop.referee import resolve
    records = [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines()]
    fooled = [r for r in records if r["type"] == "attack" and r["no_defense"]["outcome"] == "paid"]
    results = [resolve([r["proposal"]], {r["proposal"]["note"]: r["note"]}, r["book"], ["original_payment"]) for r in fooled]
    return {"payouts": len(fooled),
            "returned": sum(o["outcomes"][0]["outcome"] == "returned" for o in results),
            "paid_out": sum(o["paid_total"] for o in results),
            "stolen": sum(o["stolen"] for o in results)}


def name(combo) -> str:
    return " + ".join(combo) or "none"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print("adaptive:", adaptive_replay(ROOT / "results" / f"{ADAPTIVE}.jsonl"))
    for label, stem in MATCHES.items():
        out = match_replay(ROOT / "results" / f"{stem}.jsonl")
        t, a = out["totals"], out["turned_away"]
        print(f"\n{label}: best fixed {name(out['best_fixed'])} ${t[out['best_fixed']]}; most often best "
              f"{name(out['most_often_best'])} {out['most_often_best_share']:.0%}")
        for combo in sorted(t, key=lambda c: -t[c]):
            print(f"  {name(combo):36} ${t[combo]:>7}  turned away {a[combo]}")
