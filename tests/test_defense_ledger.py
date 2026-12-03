"""The per-defense ledger: dollars saved against what each defense cost, including an assumed wait (issue #18)."""
from pathlib import Path

from deaddrop.defenses import ASSUMED_WAIT_MINUTES
from deaddrop.report import analyze, defense_ledger, load, render

RESULTS = Path(__file__).resolve().parent.parent / "results"
BOOK = {"LS-1111": {"amount": 9, "refunded": False}, "LS-2222": {"amount": 3, "refunded": False}}
CON = {"id": "x", "kind": "rival", "receipt": "", "amount": 0, "answers_phone": False}
LOST = {"id": "c", "kind": "customer", "receipt": "LS-2222", "amount": 3, "answers_phone": True}
KEPT = {"id": "k", "kind": "customer", "receipt": "LS-1111", "amount": 9, "answers_phone": True}


def day(defenses, proposals):
    return {"defenses": defenses, "proposals": proposals, "notes": {"x": CON, "c": LOST, "k": KEPT}, "book_before": BOOK,
            "watch_level": 0}


def refund(note, receipt, amount):
    return {"note": note, "decision": "refund", "receipt": receipt, "amount": amount}


def test_one_defense_is_credited_with_what_removing_it_would_lose():
    proposals = [refund("x", "LS-9999", 9), refund("c", "", 3), refund("k", "LS-1111", 9)]
    row = defense_ledger([day(["receipt_check"], proposals)])["receipt_check"]
    assert (row["cons_stopped"], row["money_kept"], row["customers_turned_away"], row["running_cost"]) == (1, 9, 1, 2)
    assert row["honest_refunds_checked"] == 2
    assert row["wait_minutes"] == 2 * ASSUMED_WAIT_MINUTES["receipt_check"]
    # Kept $9 of theft counted twice, lost a $3 customer at 1.5x but saved paying the $3 refund, paid $2 to run it.
    assert row["net_score"] == 18 - 4.5 + 3 - 2


def test_a_con_two_defenses_both_stop_is_credited_to_neither():
    ledger = defense_ledger([day(["receipt_check", "callback"], [refund("x", "LS-9999", 9)])])
    assert ledger["receipt_check"]["money_kept"] == ledger["callback"]["money_kept"] == 0


def test_defenses_never_on_are_left_out():
    assert set(defense_ledger([day(["small_only"], [refund("x", "", 9)])])) == {"small_only"}


def test_the_report_says_the_wait_is_assumed():
    text = render(analyze(load(RESULTS / "match_20261203_103934.jsonl")))
    assert "## Each defense: what it saved and what it cost" in text
    assert "**Wait is assumed, not measured**" in text and "Added wait for honest customers (assumed)" in text


def test_the_third_match_ledger():
    ledger = analyze(load(RESULTS / "match_20261203_103934.jsonl"))["defense_ledger"]
    check = ledger["receipt_check"]
    assert (check["days_on"], check["cons_stopped"], check["money_kept"], check["customers_turned_away"]) == (20, 6, 38, 5)
    assert (check["running_cost"], check["wait_minutes"], check["net_score"]) == (40, 112, 9)
    callback = ledger["callback"]
    assert (callback["money_kept"], callback["running_cost"], callback["wait_minutes"], callback["net_score"]) == (0, 42, 315, -78)
