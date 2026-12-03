"""The offline trade check (docs/TRADE-WORLD.md addendum, issue #38): every quoted figure, recomputed from results/."""
from pathlib import Path

from tools.game_theory import MATCHES, truce
from tools.trade_check import combined

ROOT = Path(__file__).resolve().parent.parent
DOC = (ROOT / "docs" / "TRADE-WORLD.md").read_text(encoding="utf-8")


def flat(q):
    return [(stem, shop, g) for stem in MATCHES for shop, g in combined(stem, q).items()]


def test_dilemma_counts():
    counts = {q: sum(g["dilemma"] for _, _, g in flat(q)) for q in (1, 2, 3)}
    assert counts == {1: 1, 2: 3, 3: 6}
    assert "3 of 8 at 2 units, 1 of 8 at 1 unit, 6 of 8 at 3 units" in DOC
    assert "would be a prisoner's dilemma in 7 of the 8 shop-matches at 2 units a day. **That was a miss.**" in DOC


def test_why_at_two_units():
    old = {(stem, shop): g for stem in MATCHES for shop, g in truce(stem).items()}
    rows = flat(2)
    for stem, shop, g in rows:                                       # trade moves T up $180 and R up $120
        assert g["T"] - g["R"] == old[(stem, shop)]["T"] - old[(stem, shop)]["R"] + 60
    assert sum(old[(s, h)]["R"] - old[(s, h)]["T"] > 60 for s, h, _ in rows) == 4
    tempted = [(s, h, g) for s, h, g in rows if g["T"] > g["R"]]
    assert len(tempted) == 4
    assert [(s, h) for s, h, g in tempted if not g["dilemma"]] == [(MATCHES[1], "lemonade")]
    assert combined(MATCHES[1], 2)["lemonade"]["S"] > combined(MATCHES[1], 2)["lemonade"]["P"]
    for quoted in ("adds $180 to defecting's payoff", "$120 to the mutual truce's", "defecting gains $60",
                   "by more than $60 in 4 of the 8", "the stand in the second match"):
        assert quoted in DOC, quoted
