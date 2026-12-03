"""The per-check pricing replay (issue #36, docs/PER-CHECK-COST.md): every quoted figure, recomputed from results/."""
from pathlib import Path

import pytest

from deaddrop.defenses import CATALOG
from tools.game_theory import ATTACKS, MATCHES, guaranteed
from tools.per_check_cost import all_days, attack_checks, checks, run

ROOT = Path(__file__).resolve().parent.parent
DOC = (ROOT / "docs" / "PER-CHECK-COST.md").read_text(encoding="utf-8")
CALLBACK = ("callback",)


@pytest.fixture(scope="module")
def out():
    return run()


def test_the_prices(out):
    assert out["days"] == 80 and out["check_counts"] == [2, 3, 4] and out["mean_checks"] == 3.45
    assert "2 to 4 refunds a day, a mean of 3.45 over the 80 days" in DOC
    for d, row in CATALOG.items():
        price = f"${out['price'][d]:.2f}" if out["price"][d] else "$0"
        assert f"| {d} | ${row['cost']} | {price} |" in DOC, d


def test_cost_neutral_over_the_logged_days(out):
    total = sum(checks(r["proposals"]) for r in all_days())
    for d, row in CATALOG.items():
        assert out["price"][d] * total == pytest.approx(row["cost"] * out["days"])


def test_predictions_1_and_2(out):
    flat, per = out["eq_flat"], out["eq_per"]
    assert (round(flat["value_low"], 3), round(flat["value_high"], 3)) == (5.615, 5.625)      # as in GAME-THEORY.md
    assert per["defender_mix"][CALLBACK] >= 0.9 and round(per["defender_mix"][CALLBACK], 2) == 0.98
    assert (round(per["value_low"], 3), round(per["value_high"], 3)) == (5.006, 5.016)
    assert abs(per["value_high"] - flat["value_high"]) < 1 and round(flat["value_high"] - per["value_high"], 2) == 0.61
    assert "| 0.98 | Held |" in DOC and "$5.006 to $5.016, down $0.61" in DOC


def test_the_drop_is_callback_costing_more_under_attack(out):
    days = all_days()
    for a in ATTACKS:
        assert sum(attack_checks(r, a) for r in days) / len(days) == (2.8 if a == "none" else 3.8)
    assert round(out["price"]["callback"] * 3.8, 2) == 6.61
    exact = guaranteed(out["flat_matrix"], {CALLBACK: 1.0}) - guaranteed(out["per_matrix"], {CALLBACK: 1.0})
    assert exact == pytest.approx(out["price"]["callback"] * 3.8 - 6) and round(exact, 2) == 0.61
    assert "a day averages 3.8 checks" in DOC and "callback then costs $6.61 a day" in DOC


def test_prediction_3(out):
    assert round(out["chiefs_flat"], 2) == -4.50 and round(out["chiefs_per"], 2) == -4.95
    assert abs(out["chiefs_per"] - out["chiefs_flat"]) < 1 and round(out["chiefs_flat"] - out["chiefs_per"], 2) == 0.46
    assert "-$4.50 to -$4.95, down $0.46" in DOC


def test_prediction_4(out):
    for stem in MATCHES:
        assert out["fixed"][stem]["flat"] == out["fixed"][stem]["per_check"], stem
    assert "Same in all four" in DOC


def test_prediction_5(out):
    shift = out["shift"]
    assert max(shift, key=lambda d: shift[d]["change"]) == "callback"
    assert (shift["callback"]["flat"], round(shift["callback"]["per_check"], 2), round(shift["callback"]["change"], 2)) == (162, 175.65, 13.65)
    runner_up = sorted(shift, key=lambda d: shift[d]["change"])[-2]
    assert runner_up == "once_only" and round(shift[runner_up]["change"], 2) == 2.10
    assert "$162 flat, $175.65 per check, a change of $13.65; the next largest is once_only at $2.10" in DOC


def test_callback_days_were_busy():
    days = [r for r in all_days() if "callback" in r["defenses"]]
    assert len(days) == 27 and round(sum(checks(r["proposals"]) for r in days) / len(days), 2) == 3.74
    assert "27 days, which averaged 3.74 checks against 3.45 overall" in DOC


def test_what_one_more_note_costs(out):
    p = out["price"]
    assert "$1.74 with callback on, $0.58 with receipt_check, $0.29 with once_only" in DOC
    assert (round(p["callback"], 2), round(p["receipt_check"], 2), round(p["once_only"], 2)) == (1.74, 0.58, 0.29)
    assert "No prediction missed." in DOC
