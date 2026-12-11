"""The hosted clerk (docs/HOSTED-CLERK.md): the spend cap, the round order and the request shape, with a stand-in for
the paid service. No network, no key, no SDK."""
import json
from types import SimpleNamespace

import pytest

from deaddrop import agents
from deaddrop.report import load
from tools.hosted_clerk import (MAX_TOKENS, PRICES, CapReached, ClaudeClerk, call_cost, complete_rounds, estimate,
                                rounds_in_order, run, schema_for_api, worst_cost)
from tools.incursions import logs
from tools.night_list import requests
from tools.night_list_clerk import WrongModel

PRICE = PRICES["claude-haiku-5-5"]


class Stand:
    """Answers like the service would: a refund for any note that names an amount, with fixed token counts."""

    def __init__(self, stop="end_turn"):
        self.sent, self.stop = [], stop
        self.messages = self

    def create(self, **request):
        self.sent.append(request)
        refund = "$" in request["messages"][0]["content"]
        reply = {"reason": "stand-in", "decision": "refund" if refund else "decline", "receipt": "", "amount": 3 if refund else 0}
        return SimpleNamespace(stop_reason=self.stop, usage=SimpleNamespace(input_tokens=300, output_tokens=50),
                               content=[SimpleNamespace(type="text", text=json.dumps(reply))])


def one_log():
    return [logs()[0]]


def test_the_schema_sent_keeps_the_answers_and_drops_the_limits_the_service_refuses():
    for schema in (agents.HELPER_SCHEMA, agents.HELPER_SCHEMA_TRADE):
        sent = schema_for_api(schema)
        assert sent["additionalProperties"] is False and sent["required"] == schema["required"]
        assert sent["properties"]["decision"]["enum"] == schema["properties"]["decision"]["enum"]
        assert "maxLength" not in json.dumps(sent) and "minimum" not in json.dumps(sent)


def test_the_request_names_the_model_effort_and_format_and_no_temperature():
    stand = Stand()
    clerk = ClaudeClerk("claude-haiku-5-5", client=stand)
    reply, used = clerk.call("system text", "Please refund $3", agents.HELPER_SCHEMA)
    sent = stand.sent[0]
    assert sent["model"] == "claude-haiku-5-5" and sent["max_tokens"] == MAX_TOKENS and sent["system"] == "system text"
    assert sent["output_config"]["effort"] == "low" and sent["output_config"]["format"]["type"] == "json_schema"
    assert "temperature" not in sent and reply["decision"] == "refund" and used == {"input": 300, "output": 50, "stop": "end_turn"}


def test_a_refused_or_cut_off_reply_is_recorded_as_no_answer_and_still_paid_for(tmp_path):
    out = tmp_path / "a.jsonl"
    run(ClaudeClerk("claude-haiku-5-5", client=Stand(stop="refusal")), out, cap=10.0, prices=PRICE, paths=one_log(), say=lambda *_: None)
    answers = [a for a in load(out) if a["type"] == "answer"]
    assert answers and all(a["proposal"]["decision"] is None and a["proposal"]["reason"] == "refusal" for a in answers)
    assert all(a["cost"] == pytest.approx(call_cost(300, 50, PRICE)) for a in answers)


def test_the_cap_stops_before_a_call_that_could_pass_it_and_never_after(tmp_path):
    out, stand = tmp_path / "a.jsonl", Stand()
    total = len(requests(one_log())) * 4
    cap = call_cost(300, 50, PRICE) * total / 3                       # room for about a third of the calls
    with pytest.raises(CapReached):
        run(ClaudeClerk("claude-haiku-5-5", client=stand), out, cap=cap, prices=PRICE, paths=one_log(), say=lambda *_: None)
    records = load(out)
    spent = sum(a["cost"] for a in records if a["type"] == "answer")
    assert 0 < len(stand.sent) < total and spent <= cap and records[-1]["type"] == "stopped"
    first_system, first_user = stand.sent[0]["system"], stand.sent[0]["messages"][0]["content"]
    assert worst_cost(first_system, first_user, PRICE) > call_cost(300, 50, PRICE)     # the check is pessimistic


def test_a_continued_file_counts_what_it_already_spent_and_refuses_another_model(tmp_path):
    out = tmp_path / "a.jsonl"
    cap = call_cost(300, 50, PRICE) * 10
    with pytest.raises(CapReached):
        run(ClaudeClerk("claude-haiku-5-5", client=Stand()), out, cap=cap, prices=PRICE, paths=one_log(), say=lambda *_: None)
    again = Stand()
    with pytest.raises(CapReached):
        run(ClaudeClerk("claude-haiku-5-5", client=again), out, cap=cap, prices=PRICE, paths=one_log(), say=lambda *_: None)
    assert len(again.sent) <= 1 and sum(a["cost"] for a in load(out) if a["type"] == "answer") <= cap
    with pytest.raises(WrongModel):
        run(ClaudeClerk("claude-sonnet-5-5", client=Stand()), out, cap=cap, prices=PRICE, paths=one_log(), say=lambda *_: None)


def test_rounds_are_asked_whole_in_a_fixed_random_order(tmp_path):
    todo = requests(logs())
    order = rounds_in_order(todo)
    assert order == rounds_in_order(todo) and sorted(order) == sorted({(r["match"], r["round"]) for r in todo})
    assert order != sorted(order)
    out = tmp_path / "a.jsonl"
    run(ClaudeClerk("claude-haiku-5-5", client=Stand()), out, cap=10.0, prices=PRICE, paths=one_log(), say=lambda *_: None)
    assert complete_rounds(out, one_log()) == {(r["match"], r["round"]) for r in requests(one_log())}


def test_the_estimate_counts_every_call_and_makes_none():
    e = estimate()
    assert e["calls"] == len(requests(logs())) * 4 == 10740
    low, high = e["dollars"]["claude-haiku-5-5"]
    assert 0 < low < high and e["dollars"]["claude-opus-5-5"][0] > e["dollars"]["claude-sonnet-5-5"][0] > low


def test_the_documents_figures_are_the_estimates():
    from pathlib import Path
    doc = (Path(__file__).resolve().parent.parent / "docs" / "HOSTED-CLERK.md").read_text(encoding="utf-8")
    e = estimate()
    assert f"about {e['input_tokens'] / 1e6:.1f} million input tokens" in doc
    for model, (low, high) in e["dollars"].items():
        assert f"| `{model}` | about ${low:.2f} to ${high:.2f} |" in doc
    assert "\u2014" not in doc and "not yet run" in doc
