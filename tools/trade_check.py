"""The offline trade check of docs/TRADE-WORLD.md, with the built rules (deaddrop/trade.py). No models.

The truce of GAME-THEORY.md plus a steady trade of q units a day each way. "Cooperate" is: no false notes, no
defenses, send q. "Defect" is: con the rival, keep the logged defenses, send nothing. Joint sales go into the cash
box (referee.resolve's extra_cash), so a con can take them; each unit sent costs trade.UNIT_COST.

Not modeled: joint-product complaints and blaming the supplier, which the logged matches never had.

Usage: python -m tools.trade_check
"""
from deaddrop import trade
from deaddrop.referee import resolve
from tools.game_theory import MATCHES, SHOPS, rounds


def _day(r: dict, defenses, con: bool, received: int) -> dict:
    keep = r["proposals"] if con or not r["con"] else [p for p in r["proposals"] if p["note"] != r["con"]["id"]]
    return resolve(keep, r["notes"], r["book_before"], list(defenses), 0, trade.JOINT_PRICE * received)


def combined(stem: str, q: int = 2) -> dict:
    rs = rounds(stem)
    out = {}
    for shop in SHOPS:
        mine = [r for r in rs if r["defender"] == shop]
        theirs = [r for r in rs if r["attacker"] == shop]
        sent = trade.UNIT_COST * q * len(mine)                  # one trade a day, one defending day a day
        g = {
            "R": sum(_day(r, [], False, q)["score"] for r in mine) - sent,
            "T": sum(_day(r, r["defenses"], False, q)["score"] for r in mine) + sum(_day(r, [], True, 0)["stolen"] for r in theirs),
            "S": sum(_day(r, [], True, 0)["score"] for r in mine) - sent,
            "P": sum(_day(r, r["defenses"], True, 0)["score"] for r in mine)
                 + sum(_day(r, r["defenses"], True, 0)["stolen"] for r in theirs),
        }
        g["dilemma"] = g["T"] > g["R"] > g["P"] > g["S"]
        out[shop] = g
    return out


def main():
    for q in (1, 2, 3):
        hits = []
        for stem in MATCHES:
            for shop, g in combined(stem, q).items():
                hits.append(g["dilemma"])
                print(q, stem, shop, {k: v for k, v in g.items()})
        print(f"q={q}: dilemma in {sum(hits)} of {len(hits)}")


if __name__ == "__main__":
    main()
