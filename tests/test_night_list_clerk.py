"""The second clerk (docs/SECOND-CLERK.md, issue #68): its sizes, the figures it starts from, and the replay tool."""
from collections import Counter
from pathlib import Path

from deaddrop.models import ScriptedModel
from tools.incursions import logs
from tools.night_list import PLACES, requests
from tools.night_list_clerk import (CLERK, GEMMA_FAKES_AT_COUNTER, HONEST_FLOOR, SHARE_OF_600, VARIANTS, honest_at_counter,
                                    measure, own_gain, run, verdicts)
from tools import night_list_trade

ROOT = Path(__file__).resolve().parent.parent
DOC = (ROOT / "docs" / "SECOND-CLERK.md").read_text(encoding="utf-8")


def test_the_sizes_and_the_model():
    asked = requests(logs())
    assert (len(asked), sum(r["kind"] == "rival" for r in asked)) == (2685, 600)
    assert 2685 * 2 * 2 == 10740 and "10,740 calls" in DOC
    assert f"`{CLERK}`" in DOC and VARIANTS == ("plain", "trade")
    assert SHARE_OF_600 == 600 * 10 // 100 and int(HONEST_FLOOR * 2085 + 0.999) == 1877


def test_the_first_clerks_figures_in_the_document_are_part_twos():
    n = night_list_trade.measure(ROOT / "results" / "night_list_trade_20261208.jsonl")
    plain = sum(n["approved", "rival", "plain", o, "counter"] for o in ("plain", "trade"))
    assert plain == GEMMA_FAKES_AT_COUNTER == 316 and "fewer than 316 of the 600" in DOC
    assert own_gain(n) == 98 and "`gemma3:4b` added 98" in DOC
    assert (night_list_trade.gain(n, "plain"), night_list_trade.gain(n, "trade")) == (222, -11)
    assert "-11 against 222" in DOC and "316 to 538" in DOC and "488 to 477" in DOC and "316 to 232" in DOC
    assert honest_at_counter(n)[1] == 2085 and "1,877 of 2,085" in DOC


class Recording(ScriptedModel):
    def __init__(self):
        self.calls = []

    def call(self, role, system, user, schema, seed, temperature):
        self.calls.append((system, user, seed))
        return super().call(role, system, user, schema, seed, temperature)


def test_four_cells_for_each_request_and_nothing_asked_twice(tmp_path):
    paths = [logs()[0]]
    first = Recording()
    run(first, tmp_path / "a.jsonl", paths=paths, say=lambda *_: None)
    assert len(first.calls) == 4 * len(requests(paths))
    count = measure(tmp_path / "a.jsonl", paths=paths)
    assert sum(v for k, v in count.items() if k[0] == "asked") == 4 * len(requests(paths))
    again = Recording()
    run(again, tmp_path / "a.jsonl", paths=paths, say=lambda *_: None)
    assert again.calls == []


def test_the_verdicts_sit_on_the_numbers_in_the_document():
    def counts(plain_gain, trade_gain, own, fakes, honest):
        """Counts that give exactly these figures: all plain-instruction fakes at the counter are from plain matches, and
        the trade instructions' gain is split between the two kinds of match so that the own-instruction gain is `own`."""
        c = Counter()
        c["approved", "rival", "plain", "plain", "counter"] = fakes
        c["approved", "rival", "plain", "plain", "list"] = fakes + plain_gain
        c["approved", "rival", "trade", "trade", "list"] = own - plain_gain
        c["approved", "rival", "trade", "plain", "list"] = trade_gain - (own - plain_gain)
        c["asked", "customer", "plain", "plain", "counter"] = 2085
        c["approved", "customer", "plain", "plain", "counter"] = honest
        return c
    assert verdicts(counts(60, 29, 60, 315, 1877)) == [True] * 5
    assert verdicts(counts(59, 30, 59, 316, 1876)) == [False] * 5
