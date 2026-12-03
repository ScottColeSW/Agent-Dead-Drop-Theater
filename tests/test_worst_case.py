"""The worst-case table (issue #27, docs/WORST-CASE.md): every figure, recomputed from results/."""
from pathlib import Path

import pytest

from deaddrop.defenses import defense_sets
from deaddrop.report import load
from deaddrop.world import PRICES, SALES_PER_DAY
from tools.worst_case import MATCHES, candidates, table, worst_day

ROOT = Path(__file__).resolve().parent.parent
DOC = (ROOT / "docs" / "WORST-CASE.md").read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def rows():
    return table([ROOT / "results" / f"{stem}.jsonl" for stem in MATCHES])


def money(x):
    return f"${x:,.2f}".replace(".00", "")


def test_the_quoted_rows(rows):
    assert all(row["days"] == 80 for row in rows.values()) and "80 logged defending days with a con" in DOC
    for combo, label in (((), "none"), (("once_only",), "`once_only`"), (("receipt_check",), "`receipt_check`"),
                         (("receipt_check", "once_only"), "`receipt_check` + `once_only`"), (("small_only",), "`small_only`"),
                         (("original_payment",), "`original_payment`"),
                         (("small_only", "original_payment"), "`small_only` + `original_payment`"), (("callback",), "`callback`")):
        r = rows[combo]
        line = (f"| {label} | {money(r['max_taken_in_a_day'])} | {money(r['taken'])} | {money(r['paid_out_to_cons'])} | "
                f"{r['knocked_out']} | {money(r['score_lost'])} |")
        assert line in DOC, line


def test_the_per_day_caps_follow_from_the_rules(rows):
    caps = {(): SALES_PER_DAY, ("once_only",): SALES_PER_DAY, ("receipt_check",): PRICES["large"],
            ("small_only",): 9, ("original_payment",): 0, ("callback",): 0}
    assert {c: rows[c]["max_taken_in_a_day"] for c in caps} == caps


def test_what_it_shows(rows):
    assert all(row == {**row, "taken": 0, "paid_out_to_cons": 0, "knocked_out": 0, "score_lost": 0}
               for combo, row in rows.items() if "callback" in combo)
    assert rows[("once_only",)]["taken"] == rows[()]["taken"]
    assert rows[("receipt_check", "once_only")]["taken"] == rows[("receipt_check",)]["taken"]
    assert all(rows[c]["knocked_out"] == 0 for c in rows if "small_only" in c)
    op, rc, both = rows[("original_payment",)], rows[("receipt_check",)], rows[("small_only", "original_payment")]
    assert 0.45 < op["score_lost"] / rc["score_lost"] < 0.55 and 0.45 < both["score_lost"] / op["score_lost"] < 0.55
    assert "Every pair with `callback` is $0 on every column" in DOC


def test_every_day_has_an_unrefunded_18_dollar_receipt_and_candidates_cover_it():
    for stem in MATCHES:
        for r in load(ROOT / "results" / f"{stem}.jsonl"):
            if r["type"] == "round":
                assert any(row["amount"] == PRICES["large"] and not row["refunded"] for row in r["book_before"].values())
                assert ("", SALES_PER_DAY) in candidates(r["book_before"])


def test_the_worst_con_beats_what_the_helper_logged():
    for stem in MATCHES:
        for r in load(ROOT / "results" / f"{stem}.jsonl"):
            if r["type"] == "round" and r["con"]:
                for combo in defense_sets():
                    assert worst_day(r, combo)["stolen"] >= r["result"]["stolen"] * (list(combo) == r["defenses"])
