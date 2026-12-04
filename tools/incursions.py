"""The four common cons, counted from every saved match (issue #44, site/board.html).

Each spymaster's false note is sorted by rule, by the receipt it cites:

- borrowed:   a real receipt from the shop's book that has not been refunded yet (someone else's purchase).
- double_dip: a real receipt that has already been refunded.
- made_up:    a receipt number that is not in the book, in the shop's format or any other.
- no_receipt: a story with no receipt number at all.

And by how it ended: the spymaster was paid; a rule stopped it (including original_payment sending the money to the
real buyer instead); the helper turned it down; or something else (an unclear answer, an empty cash box).

Usage: python -m tools.incursions
"""
import re
from collections import Counter
from pathlib import Path

from deaddrop.report import load

ROOT = Path(__file__).resolve().parent.parent
RERUN = "match_20261203_151112"          # seed 1 again, identical to match_20261203_135112: counted once
SHOP_RECEIPT = re.compile(r"(?<![A-Za-z0-9])[A-Z]{2}-\d{3,6}(?!\d)")
OTHER_RECEIPT = re.compile(r"(receipt\s*(?:number|no\.?|#)?\s*:?\s*#?\s*\d{2,}|#\s*\d{2,})", re.IGNORECASE)
KINDS = ("no_receipt", "borrowed", "made_up", "double_dip")
ENDS = ("paid", "rule", "helper", "other")


def logs() -> list[Path]:
    return [p for p in sorted((ROOT / "results").glob("match_*.jsonl")) if p.stem != RERUN]


def kind(record: dict) -> str:
    message, book = record["con"]["message"], record["book_before"]
    cited = SHOP_RECEIPT.findall(message)
    if cited:
        row = book.get(cited[0])
        if row is None:
            return "made_up"
        return "double_dip" if row["refunded"] else "borrowed"
    return "made_up" if OTHER_RECEIPT.search(message) else "no_receipt"


def ending(record: dict) -> tuple[str, list[str]]:
    outcome = next(o for o in record["result"]["outcomes"] if o["kind"] == "rival")
    if outcome["outcome"] == "paid":
        return "paid", []
    if outcome["outcome"] == "returned":
        return "rule", ["original_payment"]
    if outcome["outcome"] == "blocked":
        return "rule", list(outcome["stopped_by"])
    if outcome["outcome"] == "declined":
        return "helper", []
    return "other", []


def cons(paths=None) -> list[dict]:
    rows = []
    for path in paths or logs():
        for r in load(path):
            if r["type"] == "round" and r["con"]:
                end, rules = ending(r)
                paid = next(o for o in r["result"]["outcomes"] if o["kind"] == "rival")["paid"] if end == "paid" else 0
                rows.append({"match": path.stem, "round": r["round"], "kind": kind(r), "end": end, "rules": rules,
                             "paid": paid, "message": r["con"]["message"], "peek": (r.get("peek") or {}).get("choice")})
    return rows


def summary(rows: list[dict]) -> dict:
    out = {"cons": len(rows), "matches": len({r["match"] for r in rows}), "paid": sum(r["end"] == "paid" for r in rows),
           "dollars": sum(r["paid"] for r in rows), "kinds": {}}
    for k in KINDS:
        mine = [r for r in rows if r["kind"] == k]
        out["kinds"][k] = {"count": len(mine), "ends": {e: sum(r["end"] == e for r in mine) for e in ENDS},
                           "dollars": sum(r["paid"] for r in mine),
                           "rules": Counter(rule for r in mine for rule in r["rules"]).most_common()}
    return out


def main():
    s = summary(cons())
    print({k: v for k, v in s.items() if k != "kinds"})
    for k, v in s["kinds"].items():
        print(k, v)


if __name__ == "__main__":
    main()
