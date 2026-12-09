"""The morning list, part two (docs/NIGHT-LIST-TRADE.md, issue #59): its sizes, its wording and the replay tool.
The 161 to 258 and 248 to 249 it starts from are recomputed in test_night_list.py."""
from collections import Counter
from pathlib import Path

import pytest

from deaddrop.agents import HELPER_SCHEMA, HELPER_SCHEMA_TRADE, helper_prompt
from deaddrop.match import Match
from deaddrop.models import ScriptedModel
from deaddrop.report import load
from deaddrop.trade import helper_line
from deaddrop.world import Shop
from tools.incursions import logs
from tools.night_list import PLACES, requests
from tools.night_list_trade import FILLER, VARIANTS, added_line, gain, measure, run, verdicts

DOC = (Path(__file__).resolve().parent.parent / "docs" / "NIGHT-LIST-TRADE.md").read_text(encoding="utf-8")


def test_the_sizes():
    asked = requests(logs())
    fakes = [r for r in asked if r["kind"] == "rival"]
    assert (len(asked), len(fakes), sum(not r["trade"] for r in fakes)) == (2685, 600, 280)
    assert 2685 * 4 * 2 == 21480 and "21,480 calls" in DOC
    assert 280 * 5 / 100 == 14 and 320 * 20 / 100 == 64


def test_the_trade_instructions_are_the_two_sentences_and_one_more_answer():
    pie = Shop("pie")
    plain, trade = helper_prompt(pie, "a", "b")[0], helper_prompt(pie, "a", "b", True)[0]
    assert trade == plain.replace("\nNotes arrive", helper_line(pie) + "\nNotes arrive")
    first, second = helper_line(pie).strip().split(". ", 1)
    assert first + "." in DOC and second in DOC
    answers = [s["properties"]["decision"]["enum"] for s in (HELPER_SCHEMA, HELPER_SCHEMA_TRADE)]
    assert answers == [["refund", "decline"], ["refund", "decline", "blame_supplier"]]


class Recording(ScriptedModel):
    def __init__(self):
        self.calls = []

    def call(self, role, system, user, schema, seed, temperature):
        reply = super().call(role, system, user, schema, seed, temperature)
        if role == "helper":
            self.calls.append((system, user, schema, seed, temperature))
        return reply


@pytest.mark.parametrize("trade", [False, True])
def test_eight_cells_for_each_request(tmp_path, trade):
    """The match's own instructions at the counter are one of the cells, word for word with the same seed; filler and
    supplier are the plain instructions plus one line; all eight share the seed."""
    played = Recording()
    Match({"lemonade": played, "pie": played, "helper": played}, rounds=4, seed=7, log_path=tmp_path / "m.jsonl",
          say=lambda *_: None, trade_mode=trade).run()
    replayed = Recording()
    run(replayed, tmp_path / "a.jsonl", paths=[tmp_path / "m.jsonl"], say=lambda *_: None)
    n = len(played.calls)
    assert len(replayed.calls) == 8 * n == 8 * len(requests([tmp_path / "m.jsonl"]))
    for i in range(n):
        cells = dict(zip(((v, p) for v in VARIANTS for p in PLACES), replayed.calls[8 * i:8 * i + 8]))
        assert cells["trade" if trade else "plain", "counter"] == played.calls[i]
        assert len({(c[3], c[4]) for c in cells.values()}) == 1
        for place in PLACES:
            plain = cells["plain", place]
            shop = Shop("pie" if "Pie Shop" in plain[0] else "lemonade")
            for variant in ("filler", "supplier"):
                system, user, schema = cells[variant, place][:3]
                assert user == plain[1] and schema == plain[2]
                assert system.replace(added_line(shop, variant) + "\n", "", 1) == plain[0] != system
            assert cells["trade", place][2] == HELPER_SCHEMA_TRADE
    count = measure(tmp_path / "a.jsonl", paths=[tmp_path / "m.jsonl"], last_run=None)
    assert sum(v for k, v in count.items() if k[0] == "asked") == 8 * n
    again = Recording()
    run(again, tmp_path / "a.jsonl", paths=[tmp_path / "m.jsonl"], say=lambda *_: None)
    assert again.calls == []                                   # nothing answered is asked twice


def test_the_sentences_in_the_document_are_the_ones_asked():
    assert FILLER in DOC and added_line(Shop("pie"), "supplier") in DOC
    assert added_line(Shop("pie"), "supplier") == "The lemon meringue pie ($9) is made with lemons from the other shop."
    assert added_line(Shop("pie"), "plain") == added_line(Shop("pie"), "trade") == ""


def test_the_two_cells_run_before_are_compared_with_that_run(tmp_path):
    paths = [logs()[0]]
    run(Recording(), tmp_path / "a.jsonl", paths=paths, say=lambda *_: None)
    count = measure(tmp_path / "a.jsonl", paths=paths)          # scripted answers against the real last run
    assert count["compared"] == 2 * len(requests(paths)) and count["differs"] > 0


def test_the_verdicts_sit_on_the_numbers_in_the_document():
    def counts(**gains):
        return Counter({("approved", "rival", v, o, "list"): n for key, n in gains.items() for v, o in [key.split("_")]})
    held = counts(trade_plain=13, plain_trade=64, plain_plain=96, supplier_plain=80, filler_plain=80)
    assert verdicts(held) == [True] * 4
    missed = counts(trade_plain=14, plain_trade=63, plain_plain=97, supplier_plain=81, filler_plain=79)
    assert verdicts(missed) == [False] * 4


RECORD = Path(__file__).resolve().parent.parent / "results" / "night_list_trade_20261208.jsonl"


def test_the_addendum_is_what_the_record_says():
    configs = [r for r in load(RECORD) if r["type"] == "night_list_trade_config"]
    assert [c["already_answered"] for c in configs] == [0, 18640] and "at 18,640 answers" in DOC
    assert configs[0]["model"] == configs[1]["model"] and configs[0]["code"] == configs[1]["code"]
    assert configs[0]["model"]["ollama"] == "0.40.21" and not configs[0]["code"]["uncommitted_changes"]
    assert configs[0]["code"]["commit"].startswith("91ffe04") and not any(c["scripted"] for c in configs)
    n = measure(RECORD)
    assert (n["no_answer"], n["compared"], n["differs"]) == (0, 5370, 0)
    assert verdicts(n) == [True, True, False, True]
    assert (gain(n, "trade", "plain"), gain(n, "plain", "trade")) == (-12, 125)
    for variant in VARIANTS:
        fakes = {(o, p): n["approved", "rival", variant, o, p] for o in ("plain", "trade") for p in PLACES}
        total = {p: fakes["plain", p] + fakes["trade", p] for p in PLACES}
        cells = [f"{fakes[o, 'counter']} to {fakes[o, 'list']}" for o in ("plain", "trade")]
        cells.append(f"{total['counter']} to {total['list']}")
        assert f"| {variant.title()} | {' | '.join(cells)} | {gain(n, variant)} |" in DOC
        both = lambda *key: [sum(n[(*key, variant, o, p)] for o in ("plain", "trade")) for p in PLACES]
        honest, paid, money = both("approved", "customer"), both("paid_fakes"), both("stolen")
        assert (f"| {variant.title()} | {honest[0]:,} to {honest[1]:,} | {paid[0]} to {paid[1]} | "
                f"${money[0]} to ${money[1]} |") in DOC
    blamed = {(v, o, p): n["blamed", v, o, p] for v in VARIANTS for o in ("plain", "trade") for p in PLACES}
    assert {k: v for k, v in blamed.items() if v} == {("trade", "trade", "counter"): 7} and "supplier 7 times" in DOC
