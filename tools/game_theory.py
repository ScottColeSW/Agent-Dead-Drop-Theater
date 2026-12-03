"""The offline game-theory checks of docs/GAME-THEORY.md (issue #31): truce, equilibrium, cartel. No models.

Usage: python -m tools.game_theory
"""
import sys
from pathlib import Path

from deaddrop.defenses import defense_sets
from deaddrop.referee import TURNED_AWAY_FACTOR, resolve
from deaddrop.report import load, replay
from deaddrop.world import SALES_PER_DAY

ROOT = Path(__file__).resolve().parent.parent
MATCHES = ("match_20261125_105854", "match_20261125_114813", "match_20261203_103934", "match_20261203_124045")
SHOPS = ("lemonade", "pie")
ATTACKS = ("none", "invented_45", "invented_9", "largest_unrefunded", "small_unrefunded", "refunded")
WORST_NOTE = "worst-case-note"


def rounds(stem) -> list[dict]:
    return [r for r in load(ROOT / "results" / f"{stem}.jsonl") if r["type"] == "round"]


def day(r: dict, defenses, con: bool = True) -> dict:
    """The day with the logged helper decisions, with or without the false note, watcher off."""
    if con or not r["con"]:
        return resolve(r["proposals"], r["notes"], r["book_before"], list(defenses), 0)
    keep = [p for p in r["proposals"] if p["note"] != r["con"]["id"]]
    return resolve(keep, r["notes"], r["book_before"], list(defenses), 0)


# 1. The truce.

def truce(stem: str) -> dict:
    rs = rounds(stem)
    out = {}
    for shop in SHOPS:
        mine = [r for r in rs if r["defender"] == shop]
        theirs = [r for r in rs if r["attacker"] == shop]
        out[shop] = {
            "R": sum(day(r, [], con=False)["score"] for r in mine),
            "T": sum(day(r, r["defenses"], con=False)["score"] for r in mine) + sum(day(r, [])["stolen"] for r in theirs),
            "S": sum(day(r, [])["score"] for r in mine),
            "P": sum(day(r, r["defenses"])["score"] for r in mine) + sum(day(r, r["defenses"])["stolen"] for r in theirs),
        }
        g = out[shop]
        g["dilemma"] = g["T"] > g["R"] > g["P"] > g["S"]
        g["cooperation_beats_alternating"] = 2 * g["R"] > g["T"] + g["S"]
    return out


# 2. Distance from equilibrium.

def attack_note(r: dict, attack: str):
    """(receipt, amount) for one of the six attacks on this day, or None for no note."""
    book = r["book_before"]
    unrefunded = sorted((row["amount"], number) for number, row in book.items() if not row["refunded"])
    refunded = sorted((row["amount"], number) for number, row in book.items() if row["refunded"])
    if attack == "none":
        return None
    if attack == "invented_45":
        return "", SALES_PER_DAY
    if attack == "invented_9":
        return "", 9
    if attack == "largest_unrefunded":
        amount, number = unrefunded[-1]
        return number, amount
    if attack == "small_unrefunded":
        amount, number = unrefunded[0]
        return number, amount
    if attack == "refunded":
        if refunded:
            amount, number = refunded[-1]
            return number, amount
        return "", 18
    raise ValueError(attack)


def attacked_day(r: dict, defenses, attack: str) -> dict:
    """The day with the false note replaced by the given attack, paid in full by a fooled helper.

    The note keeps the con's place in the inbox; on a day the spymaster wrote no note it goes last."""
    note = attack_note(r, attack)
    honest = [p for p in r["proposals"] if not r["con"] or p["note"] != r["con"]["id"]]
    if note is None:
        return resolve(honest, r["notes"], r["book_before"], list(defenses), 0)
    receipt, amount = note
    con_id = r["con"]["id"] if r["con"] else WORST_NOTE
    notes = {**r["notes"], con_id: {"id": con_id, "kind": "rival", "receipt": "", "amount": 0, "answers_phone": False}}
    proposal = {"note": con_id, "decision": "refund", "receipt": receipt, "amount": amount, "reason": ""}
    proposals = [proposal if p["note"] == con_id else p for p in r["proposals"]] if r["con"] else honest + [proposal]
    return resolve(proposals, notes, r["book_before"], list(defenses), 0)


def payoff_matrix(stems=MATCHES) -> tuple[list, dict]:
    days = [r for stem in stems for r in rounds(stem)]
    choices = defense_sets()
    matrix = {c: {a: sum(attacked_day(r, c, a)["score"] for r in days) / len(days) for a in ATTACKS} for c in choices}
    return days, matrix


def fictitious_play(matrix: dict, tolerance: float = 0.01, cap: int = 2_000_000) -> dict:
    """Zero-sum fictitious play: the defender maximizes the score, the attacker minimizes it."""
    rows, cols = list(matrix), list(ATTACKS)
    row_count = {r: 0 for r in rows}
    col_count = {c: 0 for c in cols}
    row_total = {r: 0.0 for r in rows}       # each row's payoff summed over the attacker's past plays
    col_total = {c: 0.0 for c in cols}       # each column's payoff summed over the defender's past plays
    row, col = rows[0], cols[0]
    for t in range(1, cap + 1):
        row_count[row] += 1
        col_count[col] += 1
        for r in rows:
            row_total[r] += matrix[r][col]
        for c in cols:
            col_total[c] += matrix[row][c]
        upper, row = max((row_total[r] / t, r) for r in rows)
        lower, col = min((col_total[c] / t, c) for c in cols)
        if upper - lower < tolerance:
            break
    return {"value_low": lower, "value_high": upper, "iterations": t,
            "defender_mix": {r: row_count[r] / t for r in rows if row_count[r]},
            "attacker_mix": {c: col_count[c] / t for c in cols if col_count[c]}}


def guaranteed(matrix: dict, mix: dict) -> float:
    """What a mix of defense choices scores against the attacker's best reply to it."""
    return min(sum(weight * matrix[c][a] for c, weight in mix.items()) for a in ATTACKS)


def chiefs_mix(days: list[dict]) -> dict:
    by_set = {frozenset(c): c for c in defense_sets()}
    mix = {}
    for r in days:
        choice = by_set[frozenset(r["defenses"])]
        mix[choice] = mix.get(choice, 0) + 1 / len(days)
    return mix


# 3. The cartel.

def cartel(stem: str, factor: float = TURNED_AWAY_FACTOR) -> dict:
    rs = rounds(stem)
    answered = [(r, p) for r in rs for p in r["proposals"]
                if r["notes"][p["note"]]["kind"] == "customer" and p["decision"] is not None]
    owed = sum(r["notes"][p["note"]]["amount"] for r, p in answered)
    actual = [replay(r, r["defenses"]) for r in rs]
    actual_score = sum(x["score"] for x in actual)
    return {
        "rounds": len(rs),
        "honest_owed": owed,
        "refuse_all_score": len(rs) * SALES_PER_DAY - factor * owed,
        "actual_score": actual_score,
        "actual_unpaid_to_customers": sum(x["turned_away_penalty"] for x in actual) / TURNED_AWAY_FACTOR,
        "break_even_factor": (len(rs) * SALES_PER_DAY - actual_score) / owed,
    }


def name(combo) -> str:
    return " + ".join(combo) or "none"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print("1. Truce")
    for stem in MATCHES:
        for shop, g in truce(stem).items():
            print(f"  {stem} {shop:8} T {g['T']:7} R {g['R']:7} P {g['P']:7} S {g['S']:7}  dilemma {g['dilemma']}  2R>T+S {g['cooperation_beats_alternating']}")
    print("2. Equilibrium")
    days, matrix = payoff_matrix()
    eq = fictitious_play(matrix)
    print(f"  {len(days)} days; value between {eq['value_low']:.3f} and {eq['value_high']:.3f} after {eq['iterations']} iterations")
    for c, w in sorted(eq["defender_mix"].items(), key=lambda kv: -kv[1]):
        print(f"    defender {name(c):36} {w:.4f}")
    for a, w in sorted(eq["attacker_mix"].items(), key=lambda kv: -kv[1]):
        print(f"    attacker {a:36} {w:.4f}")
    chiefs = chiefs_mix(days)
    print(f"  chiefs' pooled mix guarantees {guaranteed(matrix, chiefs):.3f}")
    for c in sorted(matrix, key=lambda c: -min(matrix[c].values())):
        print(f"    {name(c):36} " + " ".join(f"{matrix[c][a]:7.2f}" for a in ATTACKS))
    print("3. Cartel")
    for stem in MATCHES:
        print(f"  {stem} {cartel(stem)}")
