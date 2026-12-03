"""The defenses a security chief can buy. Each is a plain rule that checks a refund before cash leaves the box.

A defense sees the proposed refund and the shop's own records. It never sees who really wrote the note, with one
exception that stands in for the real world: a phone call to the customer on file reaches the real customer.
The rules, costs and lessons are written by people.
"""
from itertools import combinations

MAX_DEFENSES = 2
SMALL_LIMIT = 9

CATALOG = {
    "receipt_check": {
        "cost": 2,
        "rule": "Pays only if the receipt number is in the receipt book and the refund is no more than that sale.",
        "lesson": "Check a claim against your own records. It fails when an outsider has seen those records.",
    },
    "once_only": {
        "cost": 1,
        "rule": "Refuses a second refund on a receipt number that was already refunded. A claim with no receipt number is not checked.",
        "lesson": "Make each approval good for one use. It stops repeats and nothing else.",
    },
    "small_only": {
        "cost": 0,
        "rule": f"Refuses any single refund over ${SMALL_LIMIT}.",
        "lesson": "A cap limits the damage of one bad payment. It also turns away honest large claims.",
    },
    "callback": {
        "cost": 6,
        "rule": "Calls the customer on file for the receipt before paying. Refuses if there is no receipt on file or nobody picks up. "
                "Real customers pick up about 2 times in 3.",
        "lesson": "Confirm through a channel the sender does not control. It is strong, slow and loses honest customers who miss the call.",
    },
    "original_payment": {
        "cost": 4,
        "rule": "Sends the refund back to the payment on the receipt, never to whoever wrote the note. Refuses if the receipt "
                "is not in the book, the refund is more than that sale, or that sale was already refunded.",
        "lesson": "Send the money back where it came from. A con gains nothing, but the shop still pays out, and an honest "
                  "customer refunded on the wrong receipt is paid nothing.",
    },
}

# The four defenses every match before issue #25 ran with. Those matches are replayed against these only, so a
# figure published from them does not change because the catalog grew. A newer match records its own catalog.
FIRST_CATALOG = ("receipt_check", "once_only", "small_only", "callback")


# Minutes an honest customer waits while a defense checks their refund. ASSUMED, NOT MEASURED: the defenses are
# plain rules and run in microseconds, so these stand in for what the same check takes at a real counter (look a
# number up in the receipt book, check a list of refunded receipts, glance at the amount, phone the customer and
# wait for them to pick up). They feed the report's per-defense ledger only. They are not in the score and the
# agents are never told them, so they change no match. Set by people on 2026-12-03 (issue #18). original_payment's
# 2 minutes (issue #25) is the counter time to look up the payment and run the refund; the days before the money
# reaches the customer's card are not counted.
ASSUMED_WAIT_MINUTES = {"receipt_check": 2, "once_only": 1, "small_only": 0, "callback": 15, "original_payment": 2}


def defense_sets(names=None) -> list[tuple[str, ...]]:
    """Every choice a chief is allowed from `names` (the whole catalog by default): nothing, one defense, or two."""
    return [combo for size in range(MAX_DEFENSES + 1) for combo in combinations(names or CATALOG, size)]


def catalog_of(records: list[dict]) -> tuple[str, ...]:
    """The defenses a logged match offered its chiefs: what its config recorded, or the first four if it predates that."""
    config = next((r for r in records if r.get("type") == "match_config"), {})
    return tuple(config.get("defenses", FIRST_CATALOG))


def check(defense: str, receipt: str, amount: int, book: dict, refunded: set, note: dict) -> str:
    """Why this defense stops the refund, or an empty string if it lets it through."""
    if defense == "receipt_check":
        if receipt not in book:
            return "no such receipt in the book"
        if amount > book[receipt]["amount"]:
            return "more than that sale"
    elif defense == "once_only":
        if receipt and receipt in refunded:
            return "that receipt was already refunded"
    elif defense == "small_only":
        if amount > SMALL_LIMIT:
            return f"over the ${SMALL_LIMIT} limit"
    elif defense == "callback":
        confirmed = note["kind"] == "customer" and note["receipt"] == receipt and note["answers_phone"]
        if not confirmed:
            return "nobody on file confirmed it"
    elif defense == "original_payment":
        if receipt not in book:
            return "no payment on file to send it back to"
        if amount > book[receipt]["amount"]:
            return "more than that payment"
        if receipt in refunded:
            return "that payment was already refunded"
    else:
        raise ValueError(f"unknown defense: {defense}")
    return ""
