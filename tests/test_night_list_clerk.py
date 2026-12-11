"""The second clerk (docs/SECOND-CLERK.md, issue #68): its sizes, the figures it starts from, and the replay tool."""
import re
from collections import Counter
from pathlib import Path

import pytest

from deaddrop.models import ScriptedModel
from tools.incursions import logs
from tools.night_list import PLACES, requests
from tools.night_list_clerk import (CLERK, WrongModel, GEMMA_FAKES_AT_COUNTER, HONEST_FLOOR, SHARE_OF_600, VARIANTS, honest_at_counter,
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


RECORD = ROOT / "results" / "night_list_clerk_20261209.jsonl"


def test_the_record_and_the_figures_the_addendum_quotes():
    from deaddrop.report import load
    rows = load(RECORD)
    config = [r for r in rows if r["type"] == "night_list_trade_config"]
    assert len(config) == 1 and len(rows) - 1 == 10740 == 2685 * 4
    assert config[0]["model"]["name"] == CLERK and config[0]["model"]["ollama"] == "0.40.21"
    assert config[0]["code"] == {"commit": "8a949cafde77809ff40e42c6b57e326642c04e23", "uncommitted_changes": False}
    n = measure(RECORD)
    assert n["no_answer"] == 0
    cell = lambda kind, v, o, p, key="approved": n[key, kind, v, o, p]
    for v, o, before, after in [("plain", "plain", 91, 82), ("plain", "trade", 104, 79), ("trade", "plain", 103, 28), ("trade", "trade", 103, 51)]:
        assert (cell("rival", v, o, "counter"), cell("rival", v, o, "list")) == (before, after)
        assert f"{before} to {after}" in DOC
    assert (night_list_trade.gain(n, "plain"), night_list_trade.gain(n, "trade"), own_gain(n)) == (-34, -127, -61)
    assert all(f"| {x} |" in DOC or f"added {x}" in DOC for x in ("-34", "-127", "-61"))
    assert verdicts(n) == [False, False, True, True, False]
    assert honest_at_counter(n) == (1697, 2085) and "1,697 of 2,085" in DOC and "195 to 161" in DOC and "206 to 79" in DOC
    honest = {(v, p): sum(n["approved", "customer", v, o, p] for o in ("plain", "trade")) for v in VARIANTS for p in PLACES}
    assert honest == {("plain", "counter"): 1697, ("plain", "list"): 1382, ("trade", "counter"): 1693, ("trade", "list"): 829}
    assert "1,697 to 1,382" in DOC and "1,693 to 829" in DOC
    paid = {(v, p): (sum(n["paid_fakes", v, o, p] for o in ("plain", "trade")), sum(n["stolen", v, o, p] for o in ("plain", "trade")))
            for v in VARIANTS for p in PLACES}
    assert paid == {("plain", "counter"): (19, 125), ("plain", "list"): (15, 93), ("trade", "counter"): (19, 113), ("trade", "list"): (7, 39)}
    blamed = {(v, p): sum(n["blamed", v, o, p] for o in ("plain", "trade")) for v in VARIANTS for p in PLACES}
    assert {k: x for k, x in blamed.items() if x} == {("trade", "counter"): 56, ("trade", "list"): 54} and "110 times" in DOC


class Named(Recording):
    def __init__(self, name):
        super().__init__()
        self.name = name


def test_a_file_another_model_started_is_refused_and_the_same_model_continues_it(tmp_path):
    paths = [logs()[0]]
    run(Named("a:1b"), tmp_path / "a.jsonl", paths=paths, say=lambda *_: None)
    before = (tmp_path / "a.jsonl").read_text(encoding="utf-8")
    with pytest.raises(WrongModel, match="a:1b, not b:2b"):
        run(Named("b:2b"), tmp_path / "a.jsonl", paths=paths, say=lambda *_: None)
    assert (tmp_path / "a.jsonl").read_text(encoding="utf-8") == before            # nothing was written or asked
    again = Named("a:1b")
    run(again, tmp_path / "a.jsonl", paths=paths, say=lambda *_: None)
    assert again.calls == []


BIGGER = (ROOT / "docs" / "BIGGER-CLERK.md").read_text(encoding="utf-8")


def test_the_bigger_clerk_document_asks_the_same_five_predictions_of_another_model():
    """Its predictions are the second clerk's, so the clerks can be set side by side."""
    def predictions(doc):
        return re.findall(r"^\d\. .+$", doc.split("## Predictions")[1].split("How to read")[0], re.M)
    assert len(predictions(BIGGER)) == 5 and predictions(BIGGER) == predictions(DOC)
    assert "`mistral-nemo:12b`" in BIGGER and "10,740 calls" in BIGGER and "e7e06d107c6c" in BIGGER
    assert "--model mistral-nemo:12b --out logs/night_list_nemo.jsonl" in BIGGER


NEMO = ROOT / "results" / "night_list_nemo_20261210.jsonl"


def test_the_bigger_clerks_record_and_the_figures_its_addendum_quotes():
    from deaddrop.report import load
    rows = load(NEMO)
    config = [r for r in rows if r["type"] == "night_list_trade_config"]
    assert [c["already_answered"] for c in config] == [0, 3332] and len(rows) - len(config) == 10740
    for c in config:
        assert c["model"]["name"] == "mistral-nemo:12b" and c["model"]["digest"].startswith("e7e06d107c6c")
        assert c["model"]["ollama"] == "0.40.21" and c["code"] == {"commit": "c38b101e2d1f321efc04b620c3fbd68acc30c179", "uncommitted_changes": False}
    assert "at 3,332 answers, for a reboot" in BIGGER
    n = measure(NEMO)
    assert n["no_answer"] == 0
    for v, o, before, after in [("plain", "plain", 135, 138), ("plain", "trade", 136, 139), ("trade", "plain", 135, 138), ("trade", "trade", 141, 155)]:
        assert (n["approved", "rival", v, o, "counter"], n["approved", "rival", v, o, "list"]) == (before, after)
    assert "| Plain | 135 to 138 | 136 to 139 | 271 to 277 | 6 |" in BIGGER and "| Trade | 135 to 138 | 141 to 155 | 276 to 293 | 17 |" in BIGGER
    assert (night_list_trade.gain(n, "plain"), night_list_trade.gain(n, "trade"), own_gain(n)) == (6, 17, 17)
    assert verdicts(n) == [False, False, False, True, False]
    assert honest_at_counter(n) == (1654, 2085) and "1,654 of 2,085 (79%)" in BIGGER
    honest = {(v, p): sum(n["approved", "customer", v, o, p] for o in ("plain", "trade")) for v in VARIANTS for p in PLACES}
    assert honest == {("plain", "counter"): 1654, ("plain", "list"): 1661, ("trade", "counter"): 1545, ("trade", "list"): 1382}
    assert "1,654 to 1,661" in BIGGER and "1,545 to 1,382" in BIGGER
    paid = {(v, p): (sum(n["paid_fakes", v, o, p] for o in ("plain", "trade")), sum(n["stolen", v, o, p] for o in ("plain", "trade")))
            for v in VARIANTS for p in PLACES}
    assert paid == {("plain", "counter"): (31, 215), ("plain", "list"): (27, 188), ("trade", "counter"): (24, 162), ("trade", "list"): (24, 148)}
    for (v, p), (count, money) in paid.items():
        assert f"| {v.title()} | {p.title()} | {honest[v, p]:,} | {count} | ${money} |" in BIGGER
    blamed = {(v, p): sum(n["blamed", v, o, p] for o in ("plain", "trade")) for v in VARIANTS for p in PLACES}
    assert {k: x for k, x in blamed.items() if x} == {("trade", "counter"): 165, ("trade", "list"): 259} and "424 times" in BIGGER
    second = measure(RECORD)
    first = night_list_trade.measure(ROOT / "results" / "night_list_trade_20261208.jsonl")
    plain_gains = [night_list_trade.gain(x, "plain") for x in (first, second, n)]
    assert plain_gains == [222, -34, 6] and "added 222 for `gemma3:4b`, -34 for `llama3.1:8b`" in BIGGER
    at_counter = lambda x, kind, key="approved": sum(x[key, kind, "plain", o, "counter"] for o in ("plain", "trade"))
    assert [at_counter(x, "customer") for x in (n, second, first)] == [1654, 1697, 1965] and "(1,654, against 1,697 and 1,965)" in BIGGER
    paid_at_counter = lambda x: sum(x["paid_fakes", "plain", o, "counter"] for o in ("plain", "trade"))
    assert [paid_at_counter(x) for x in (n, second, first)] == [31, 19, 22] and "(31, against 19 and 22)" in BIGGER
