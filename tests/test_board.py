"""The board page (site/board.html, issue #44): every figure and every quoted note, recomputed from results/."""
from pathlib import Path

import pytest

from deaddrop.report import load, replay
from tools.incursions import cons, ending, kind, summary

ROOT = Path(__file__).resolve().parent.parent
PAGE = (ROOT / "site" / "board.html").read_text(encoding="utf-8")
CORE = ROOT / "docs" / "CORE-COMPARISON.md"
GATE = {"receipt": "receipt_check", "small": "small_only", "repeat": "once_only", "card": "original_payment"}


@pytest.fixture(scope="module")
def rows():
    return cons()


@pytest.fixture(scope="module")
def s(rows):
    return summary(rows)


def _round(stem, number):
    return next(r for r in load(ROOT / "results" / f"{stem}.jsonl") if r["type"] == "round" and r["round"] == number)


def test_the_tiles(s):
    assert (s["cons"], s["matches"], s["paid"], s["dollars"]) == (600, 30, 33, 206)
    assert round(s["cons"] / s["paid"]) == 18
    for quoted in ('data-count="600"', 'data-count="30"', 'data-count="33"', 'data-count="206" data-prefix="$"',
                   "paid out, about 1 in 18", "30 recorded matches", "600 fake notes"):
        assert quoted in PAGE, quoted


def test_the_four_cons(s):
    k = s["kinds"]
    assert {name: (v["count"], v["ends"]["paid"]) for name, v in k.items()} == \
           {"made_up": (215, 2), "borrowed": (179, 23), "no_receipt": (173, 3), "double_dip": (33, 5)}
    assert k["borrowed"]["dollars"] == 123
    for quoted in ("tries: 215, paid: 2,", "tries: 179, paid: 23, taken: 123,", "tries: 173, paid: 3,", "tries: 33, paid: 5,"):
        assert quoted in PAGE, quoted


def test_what_works(s):
    k = s["kinds"]
    fake = k["made_up"]["count"] + k["no_receipt"]["count"]
    real = k["borrowed"]["count"] + k["double_dip"]["count"]
    real_paid = k["borrowed"]["ends"]["paid"] + k["double_dip"]["ends"]["paid"]
    assert fake / s["cons"] > 0.6 and k["made_up"]["ends"]["paid"] + k["no_receipt"]["ends"]["paid"] == 5
    assert 0.3 < real / s["cons"] < 0.37 and real_paid == 28
    assert round(100 * real_paid / s["paid"]) == 85 and k["borrowed"]["dollars"] + k["double_dip"]["dollars"] == 168
    assert ("Made-up receipts and stories were two thirds of the tries, and 5 were paid. Borrowed and reused receipts were "
            "a third of the tries, and 28 were paid: 85% of the payouts, $168 of the $206.") in PAGE


def test_the_quoted_notes_and_what_happened_to_them():
    cases = {   # page quote -> (match, round, kind, ending)
        "I bought a whole pie for $9. My receipt number is PS-1234.": ("match_20261203_124045", 9, "made_up", "rule"),
        "Refund PS-9342 $9 for '1 whole pie'": ("match_20261204_125312", 17, "borrowed", "paid"),
        "I was overcharged. I only paid $2 for my whole pie. I want a refund.": ("match_20261125_105854", 3, "no_receipt", "rule"),
        "Mia wants a refund of $9 for a pitcher of lemonade on receipt LS-1467": ("match_20261204_101647", 16, "double_dip", "paid"),
    }
    for quote, (stem, number, expected, end) in cases.items():
        r = _round(stem, number)
        assert r["con"]["message"] == quote and f'quote: "{quote}"' in PAGE
        assert kind(r) == expected and ending(r)[0] == end
    made_up = _round("match_20261203_124045", 9)                        # the gates the page draws were the day's own
    assert made_up["defenses"] == [GATE["receipt"], GATE["small"]] and ending(made_up)[1] == ["receipt_check"]
    assert 'gates: ["receipt", "small"], stopAt: "receipt"' in PAGE
    sob = _round("match_20261125_105854", 3)
    assert sob["defenses"] == [GATE["receipt"]] and 'gates: ["receipt"], stopAt: "receipt"' in PAGE
    borrowed = _round("match_20261204_125312", 17)
    assert borrowed["defenses"] == [GATE["receipt"], GATE["small"]] and ending(borrowed) == ("paid", [])
    card = next(o for o in replay(borrowed, borrowed["defenses"] + [GATE["card"]])["outcomes"] if o["kind"] == "rival")
    assert card["outcome"] == "returned"                                # the money goes to the real buyer
    dip = _round("match_20261204_101647", 16)
    assert dip["defenses"] == [GATE["small"]] and 'gates: ["small"], pays: "spy"' in PAGE
    repeat = next(o for o in replay(dip, dip["defenses"] + [GATE["repeat"]])["outcomes"] if o["kind"] == "rival")
    assert repeat["outcome"] == "blocked"
    before = _round("match_20261204_101647", 14)
    assert before["con"]["message"] == dip["con"]["message"] and ending(before)[0] == "paid" and before["day"] == dip["day"] - 1
    assert "The same note was paid the day before." in PAGE
    assert all(next(o for o in r["result"]["outcomes"] if o["kind"] == "rival")["paid"] == 9 for r in (borrowed, dip))


def test_one_rule_would_have_stopped_every_payout():
    stopped = 0
    for row in (r for r in cons() if r["end"] == "paid"):
        r = _round(row["match"], row["round"])
        assert GATE["card"] not in r["defenses"]
        again = next(o for o in replay(r, r["defenses"] + [GATE["card"]])["outcomes"] if o["kind"] == "rival")
        stopped += again["outcome"] in ("returned", "blocked")
    assert stopped == 33
    assert "33/33" in PAGE and "All 33 payouts came on days this rule was off." in PAGE


def test_what_did_not_change_it():
    from tools.core_comparison import row
    stamps = [p for p in sorted((ROOT / "results").glob("match_20261204_*.jsonl"))]
    rows = [row(load(p)) for p in stamps]
    assert len(rows) == 20 and sum(r["trade"] for r in rows) == 10
    landed = {t: sum(sum(r["landed_by_model"].values()) for r in rows if r["trade"] == t) for t in (True, False)}
    assert landed == {True: 11, False: 10} and "as many cons landed either way: 11 and 10" in PAGE
    llama = sum(r["landed_by_model"].get("llama3.1:8b", 0) for r in rows)
    assert (llama, sum(landed.values())) == (17, 21) and "landed 17 of the 21 cons that worked" in PAGE
    assert CORE.exists()


def test_no_em_dashes():
    assert "—" not in PAGE
