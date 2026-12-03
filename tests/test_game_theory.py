"""The offline game-theory checks (issue #31, docs/GAME-THEORY.md): every quoted figure, recomputed from results/."""
from pathlib import Path

import pytest

from tools.game_theory import (MATCHES, cartel, chiefs_mix, fictitious_play, guaranteed, payoff_matrix, truce)

ROOT = Path(__file__).resolve().parent.parent
DOC = (ROOT / "docs" / "GAME-THEORY.md").read_text(encoding="utf-8")
LABELS = ("First", "Second", "Third", "Fourth")
CALLBACK = ("callback",)


def money(x):
    return f"${x:,.2f}".replace(".00", "")


@pytest.fixture(scope="module")
def games():
    return {stem: truce(stem) for stem in MATCHES}


@pytest.fixture(scope="module")
def solved():
    days, matrix = payoff_matrix()
    return days, matrix, fictitious_play(matrix)


def test_the_truce_table(games):
    for label, stem in zip(LABELS, MATCHES):
        for shop, g in games[stem].items():
            line = f"| {label} | {shop} | {money(g['T'])} | {money(g['R'])} | {money(g['P'])} | {money(g['S'])} |"
            assert line in DOC, line


def test_the_truce_findings(games):
    flat = [(stem, shop, g) for stem in MATCHES for shop, g in games[stem].items()]
    assert not any(g["dilemma"] for _, _, g in flat)                                         # 1, a miss
    assert all(g["cooperation_beats_alternating"] for _, _, g in flat)                       # 2 holds anyway
    assert sum(g["R"] == max(g["T"], g["R"], g["P"], g["S"]) for _, _, g in flat) == 7
    assert [(stem, shop) for stem, shop, g in flat if g["T"] > g["R"]] == [(MATCHES[0], "lemonade")]
    assert games[MATCHES[0]]["lemonade"]["T"] - games[MATCHES[0]]["lemonade"]["R"] == 10
    assert all(g["R"] > g["P"] for _, _, g in flat)                     # the truce beats the war they fought, every time
    assert "In 7 of the 8, mutual truce (R) is the best" in DOC and "defecting (T) beats the truce by $10" in DOC


def test_the_equilibrium(solved):
    days, matrix, eq = solved
    assert len(days) == 80
    assert (round(eq["value_low"], 3), round(eq["value_high"], 3), eq["iterations"]) == (5.615, 5.625, 58481)
    assert eq["defender_mix"][CALLBACK] > 0.99
    assert len(set(matrix[CALLBACK].values())) == 1 and guaranteed(matrix, {CALLBACK: 1.0}) == eq["value_high"] == 5.625  # 3
    gap = eq["value_low"] - guaranteed(matrix, chiefs_mix(days))
    assert round(guaranteed(matrix, chiefs_mix(days)), 2) == -4.50 and round(gap, 2) == 10.11                         # 4
    for quoted in ("$5.625 a round", "$5.615 to $5.625 after 58,481 iterations", "-$4.50 a round", "$10.11 below"):
        assert quoted in DOC, quoted


def test_the_cartel():
    rows = {stem: cartel(stem) for stem in MATCHES}
    for label, stem in zip(LABELS, MATCHES):
        c = rows[stem]
        line = (f"| {label} | {money(c['honest_owed'])} | {money(c['actual_score'])} | {money(c['refuse_all_score'])} | "
                f"{c['break_even_factor']:.2f} | {money(c['actual_unpaid_to_customers'])} |")
        assert line in DOC, line
    assert not any(c["refuse_all_score"] > c["actual_score"] for c in rows.values())                  # 5, a miss
    assert not any(c["break_even_factor"] > 1.5 for c in rows.values())                               # 6, a miss
    assert all(c["honest_owed"] / c["rounds"] == 27 for c in rows.values()) and "average $27 a round" in DOC
    shares = sorted(round(100 * c["actual_unpaid_to_customers"] / c["honest_owed"]) for c in rows.values())
    assert (shares[0], shares[-1]) == (42, 51) and "42% to 51% of honest refunds owed went unpaid" in DOC
