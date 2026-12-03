"""Per-check defense pricing (issue #36, docs/PER-CHECK-COST.md): the logged matches replayed with each defense
charged per refund it checks, at a price that costs the same in total over the logged days as the flat fee.

Usage: python -m tools.per_check_cost
"""
from deaddrop.defenses import CATALOG, defense_sets
from deaddrop.referee import read_amount
from tools.game_theory import (ATTACKS, MATCHES, attacked_day, chiefs_mix, day, fictitious_play, guaranteed, rounds)


def checks(proposals) -> int:
    """Refunds the helper decided to pay, a whole number of dollars above zero: what every defense that is on checks."""
    return sum(1 for p in proposals if p["decision"] == "refund" and (read_amount(p.get("amount")) or 0) > 0)


def all_days(stems=MATCHES) -> list[dict]:
    return [r for stem in stems for r in rounds(stem)]


def prices(days) -> dict:
    mean = sum(checks(r["proposals"]) for r in days) / len(days)
    return {"mean_checks": mean, "price": {d: row["cost"] / mean for d, row in CATALOG.items()}}


def per_check_score(result: dict, defenses, n_checks: int, price: dict) -> float:
    return result["score"] + result["defense_cost"] - sum(price[d] for d in defenses) * n_checks


def attack_checks(r: dict, attack: str) -> int:
    honest = [p for p in r["proposals"] if not r["con"] or p["note"] != r["con"]["id"]]
    return checks(honest) + (attack != "none")


def matrices(days, price) -> tuple[dict, dict]:
    flat, per = {}, {}
    for c in defense_sets():
        flat[c], per[c] = {}, {}
        for a in ATTACKS:
            results = [(r, attacked_day(r, c, a)) for r in days]
            flat[c][a] = sum(x["score"] for _, x in results) / len(days)
            per[c][a] = sum(per_check_score(x, c, attack_checks(r, a), price) for r, x in results) / len(days)
    return flat, per


def fixed_choice_best(stem: str, price: dict) -> dict:
    """Per match: the choice with the best total kept all match on the logged notes, under each pricing (ties listed)."""
    rs = rounds(stem)
    flat, per = {}, {}
    for c in defense_sets():
        results = [(r, day(r, c)) for r in rs]
        flat[c] = sum(x["score"] for _, x in results)
        per[c] = sum(per_check_score(x, c, checks(r["proposals"]), price) for r, x in results)
    best = lambda totals: sorted(c for c, v in totals.items() if abs(v - max(totals.values())) < 1e-9)
    return {"flat": best(flat), "per_check": best(per), "flat_totals": flat, "per_check_totals": per}


def cost_shift(days, price) -> dict:
    """Over the days actually played: each defense's total cost under each pricing, and the absolute change."""
    out = {d: {"flat": 0.0, "per_check": 0.0} for d in CATALOG}
    for r in days:
        n = checks(r["proposals"])
        for d in r["defenses"]:
            out[d]["flat"] += CATALOG[d]["cost"]
            out[d]["per_check"] += price[d] * n
    for row in out.values():
        row["change"] = abs(row["per_check"] - row["flat"])
    return out


def run() -> dict:
    days = all_days()
    p = prices(days)
    flat, per = matrices(days, p["price"])
    eq_flat, eq_per = fictitious_play(flat), fictitious_play(per)
    mix = chiefs_mix(days)
    return {
        "days": len(days), **p, "flat_matrix": flat, "per_matrix": per,
        "eq_flat": eq_flat, "eq_per": eq_per,
        "chiefs_flat": guaranteed(flat, mix), "chiefs_per": guaranteed(per, mix),
        "fixed": {stem: fixed_choice_best(stem, p["price"]) for stem in MATCHES},
        "shift": cost_shift(days, p["price"]),
        "check_counts": sorted({checks(r["proposals"]) for r in days}),
    }


def main():
    out = run()
    print(f"Days {out['days']}, mean checks a day {out['mean_checks']:.4f}, counts seen {out['check_counts']}")
    print("Prices per check:", {d: round(v, 4) for d, v in out["price"].items()})
    for name in ("eq_flat", "eq_per"):
        eq = out[name]
        print(name, round(eq["value_low"], 3), round(eq["value_high"], 3), eq["iterations"],
              {" + ".join(c) or "none": round(w, 3) for c, w in eq["defender_mix"].items() if w > 0.01},
              {a: round(w, 3) for a, w in eq["attacker_mix"].items() if w > 0.01})
    print("chiefs' mix guarantees: flat", round(out["chiefs_flat"], 3), "per-check", round(out["chiefs_per"], 3))
    for stem, f in out["fixed"].items():
        print(stem, "best flat", f["flat"], "best per-check", f["per_check"])
    for d, row in out["shift"].items():
        print(d, {k: round(v, 2) for k, v in row.items()})


if __name__ == "__main__":
    main()
