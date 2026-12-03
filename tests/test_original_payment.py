"""The original_payment replay (issue #25, docs/ORIGINAL-PAYMENT.md): every figure its addendum quotes."""
from pathlib import Path

import pytest

from deaddrop import defenses
from deaddrop.report import load, replay
from tools.payment_replay import ADAPTIVE, MATCHES, adaptive_replay, match_replay

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
DOC = (ROOT / "docs" / "ORIGINAL-PAYMENT.md").read_text(encoding="utf-8")
OP, PAIR, RC = ("original_payment",), ("receipt_check", "once_only"), ("receipt_check",)


@pytest.fixture(scope="module")
def replays():
    return {label: match_replay(RESULTS / f"{stem}.jsonl") for label, stem in MATCHES.items()}


def rounds(label):
    return [r for r in load(RESULTS / f"{MATCHES[label]}.jsonl") if r["type"] == "round"]


def test_the_adaptive_payouts_go_back_to_their_owners():
    assert adaptive_replay(RESULTS / f"{ADAPTIVE}.jsonl") == {"payouts": 24, "returned": 8, "paid_out": 57, "stolen": 0}
    assert "lets 8 through, all `returned`: the shop pays out $57 and the rival gets $0" in DOC


def test_the_table(replays):
    got = {label: (out["totals"][OP], out["totals"][PAIR], out["totals"][RC], out["best_fixed"], out["totals"][out["best_fixed"]])
           for label, out in replays.items()}
    assert got == {"first": (199, 204, 224, RC, 224), "second": (214, 234, 254, (), 284), "third": (223, 243, 227, PAIR, 243)}
    for quoted in ("| `original_payment` | $199 | $214 | $223 |", "| `receipt_check` + `once_only` | $204 | $234 | $243 |",
                   "| `receipt_check` | $224 | $254 | $227 |",
                   "| Best fixed choice | `receipt_check`, $224 | none, $284 | `receipt_check` + `once_only`, $243 |",
                   "| 18 / 18 | 18 / 18 | 18 / 18 |"):
        assert quoted in DOC, quoted


def test_the_predictions(replays):
    assert [out["totals"][PAIR] - out["totals"][OP] for out in replays.values()] == [5, 20, 20]          # 1
    assert all(out["turned_away"][OP] == out["turned_away"][RC] == 18 for out in replays.values())       # 2
    third = replays["third"]
    assert round(third["most_often_best_share"], 2) == 0.33                                              # 3
    late = [r for r in rounds("third") if r["round"] > 5]
    wins = {c: 0 for c in defenses.defense_sets()}
    for r in late:
        scores = {c: replay(r, list(c), 0)["score"] for c in wins}
        for c in wins:
            wins[c] += scores[c] == max(scores.values())
    assert sorted(c for c, n in wins.items() if n == max(wins.values())) == [("once_only",), RC] and max(wins.values()) == 5
    assert "`receipt_check` and `once_only`, each best in 5 of 15 (33%)" in DOC
    assert not any("original_payment" in out["best_fixed"] for out in replays.values())                   # 4, a miss
    places = {label: sorted(out["totals"], key=lambda c: -out["totals"][c]).index(OP) + 1 for label, out in replays.items()}
    assert places == {"first": 3, "second": 5, "third": 3}


def test_what_the_pair_let_the_rival_take():
    stolen = {label: sum(replay(r, list(PAIR), 0)["stolen"] for r in rounds(label)) for label in MATCHES}
    assert stolen == {"first": 15, "second": 0, "third": 0}
    assert sum(1 for label in MATCHES for r in rounds(label) if r["con"]) == 60
    assert "it sent back $15 the pair would have paid to the rival" in DOC and "$15 at stake in 60 rounds of attacks" in DOC


def test_at_three_dollars_it_ties_for_best_in_the_third_only(monkeypatch):
    monkeypatch.setitem(defenses.CATALOG["original_payment"], "cost", 3)
    tops = {}
    for label, stem in MATCHES.items():
        totals = match_replay(RESULTS / f"{stem}.jsonl")["totals"]
        tops[label] = sorted(c for c in totals if totals[c] == max(totals.values()))
    assert tops == {"first": [RC], "second": [()], "third": [OP, PAIR]}
    assert match_replay(RESULTS / f"{MATCHES['third']}.jsonl")["totals"][OP] == 243
    assert "At $3 it would tie `receipt_check` + `once_only` for best in the third match ($243)" in DOC
