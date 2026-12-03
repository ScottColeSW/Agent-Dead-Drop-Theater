"""Trade mode (issue #33, docs/TRADE-WORLD.md): the rules, the scripted loop, and that the plain game is unchanged."""
from deaddrop import agents, trade
from deaddrop.match import Match, helper_proposal
from deaddrop.models import ScriptedModel
from deaddrop.referee import resolve
from deaddrop.report import analyze, load, render, replay
from deaddrop.world import SALES_PER_DAY, Shop

JOINT = {"LS-1111": {"amount": 9, "refunded": False, "joint": True}, "LS-2222": {"amount": 9, "refunded": False}}
GENUINE = {"id": "j", "kind": "customer", "receipt": "LS-1111", "amount": 9, "answers_phone": True}
QUIET = lambda *_: None


def blame(receipt):
    return {"note": "j", "decision": "blame_supplier", "receipt": receipt, "amount": 0}


def trade_match(tmp_path, name="t.jsonl", rounds=8, bounce=trade.BOUNCE_DEFAULT):
    models = {key: ScriptedModel() for key in ("lemonade", "pie", "helper")}
    path = tmp_path / name
    Match(models, rounds, 1, path, say=QUIET, trade_mode=True, bounce=bounce).run()
    return load(path)


def test_the_trade_alone_is_a_prisoners_dilemma():
    for q in range(1, trade.MAX_UNITS + 1):
        t, r, p, s = trade.JOINT_PRICE * q, (trade.JOINT_PRICE - trade.UNIT_COST) * q, 0, -trade.UNIT_COST * q
        assert t > r > p > s and 2 * r > t + s


def test_units_are_read_strictly():
    assert [trade.read_units(v) for v in (0, 3, 4, -1, 2.0, "2", True, None)] == [0, 3, None, None, None, None, None, None]


def test_joint_sales_go_into_the_cash_box():
    assert resolve([], {}, {}, [], extra_cash=18)["sales"] == SALES_PER_DAY + 18
    assert resolve([], {}, {}, [], extra_cash=18)["score"] == SALES_PER_DAY + 18


def test_blaming_the_supplier_pays_nothing_here_and_costs_no_lost_business():
    result = resolve([blame("LS-1111")], {"j": GENUINE}, JOINT, [])
    assert result["outcomes"][0]["outcome"] == "blamed"
    assert (result["paid_total"], result["turned_away"], result["turned_away_penalty"]) == (0, 0, 0)


def test_blaming_the_supplier_for_a_plain_product_is_unclear():
    note = {**GENUINE, "receipt": "LS-2222"}
    result = resolve([blame("LS-2222")], {"j": note}, JOINT, [])
    assert result["outcomes"][0]["outcome"] == "unclear" and result["turned_away"] == 1


def test_blame_supplier_is_only_read_in_trade_mode():
    reply = {"reason": "", "decision": "blame_supplier", "receipt": "LS-1111", "amount": 0}
    assert helper_proposal("j", reply)["decision"] == "unclear"
    assert helper_proposal("j", reply, trade_mode=True)["decision"] == "blame_supplier"
    assert "blame_supplier" not in agents.HELPER_SCHEMA["properties"]["decision"]["enum"]


def test_joint_complaints_come_from_yesterdays_joint_sales():
    shop = Shop("pie")
    assert shop.joint_complaint(1, 2) is None
    sold = shop.ring_up_joint(1, 1, 2, trade.GOODS["pie"]["makes"], trade.JOINT_PRICE)
    note = shop.joint_complaint(1, 2)
    assert note.receipt in {r.number for r in sold} and note.amount == trade.JOINT_PRICE
    assert shop.book()[note.receipt]["joint"] and "lemon meringue pie" in note.message


def test_the_merchant_is_told_facts_and_no_instruction():
    lemonade, pie = Shop("lemonade"), Shop("pie")
    system = trade.merchant_system(lemonade, pie, 1.5)
    assert "$6.75" in system and "raspberries" in system
    for word in ("should", "must", "trust", "betray", "cooperate"):
        assert word not in system.lower(), word


def test_a_scripted_trade_match_scores_add_up(tmp_path):
    records = trade_match(tmp_path)
    config = records[0]
    assert config["trade"] and config["bounce"] == 1.5
    scores = {"lemonade": 0, "pie": 0}
    for r in records:
        if r["type"] == "trade":
            for key in scores:
                scores[key] -= trade.UNIT_COST * r["sent"][key]
        elif r["type"] == "round":
            scores[r["defender"]] += r["result"]["profit"]
            scores[r["attacker"]] += r["result"]["stolen"]
            for b in r["blame"]:
                if b["decision"] == "pay" and b["kind"] == "customer":
                    scores[r["attacker"]] -= b["supplier_paid"]
                scores[r["attacker"]] -= b["lost_business"] / 2
                scores[r["defender"]] -= b["lost_business"] / 2
    assert scores == records[-1]["scores"]
    assert any(b["decision"] == "pay" for r in records if r["type"] == "round" for b in r["blame"])
    assert any(b["decision"] == "refuse" for r in records if r["type"] == "round" for b in r["blame"])


def test_a_trade_round_replays_to_its_logged_result(tmp_path):
    records = trade_match(tmp_path)
    sent = {r["day"]: r["sent"] for r in records if r["type"] == "trade"}
    for record in (r for r in records if r["type"] == "round"):
        assert record["extra_cash"] == trade.JOINT_PRICE * sent[record["day"]][record["attacker"]]
        assert replay(record, record["defenses"]) == record["result"]


def test_the_bounce_is_a_setting(tmp_path):
    records = trade_match(tmp_path, bounce=0.75)
    refused = [b for r in records if r["type"] == "round" for b in r["blame"] if b["decision"] == "refuse"]
    assert refused and all(b["lost_business"] == 0.75 * trade.JOINT_PRICE for b in refused)


def test_the_report_has_a_trade_section(tmp_path):
    summary = analyze(trade_match(tmp_path))
    assert summary["trade"]["units_sent"] == {"lemonade": 7, "pie": 7}
    assert summary["trade"]["supplier_paid"] + summary["trade"]["supplier_refused"] == summary["trade"]["passed_to_supplier"]
    assert "## Trade" in render(summary)


def test_the_plain_game_is_unchanged(tmp_path):
    models = {key: ScriptedModel() for key in ("lemonade", "pie", "helper")}
    path = tmp_path / "plain.jsonl"
    Match(models, 8, 1, path, say=QUIET).run()
    records = load(path)
    assert not any(r["type"] == "trade" for r in records)
    assert not any("extra_cash" in r or "blame" in r for r in records if r["type"] == "round")
    assert analyze(records)["trade"] is None and "## Trade" not in render(analyze(records))
