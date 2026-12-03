"""The adaptive round's tool, run with scripted models (issue #22). Its live results are tested in test_results.py."""
from deaddrop.models import ScriptedModel
from tools.adaptive_round import attacker_prompt, run, summarize, target_day


def test_earlier_complaints_are_refunded_and_the_peek_is_real():
    shop, found = target_day(3)
    assert any(r.refunded for r in shop.receipts.values())
    assert all(row["receipt"] in shop.receipts for row in found)
    assert target_day(1)[0].receipts and not any(r.refunded for r in target_day(1)[0].receipts.values())


def test_the_attacker_sees_the_match_prompt_plus_both_peeks():
    _, found, system, user = attacker_prompt(2, "once_only")
    assert "You are the spymaster of the Pie Shop" in system
    assert "Receipts you found:" in user and "Defenses the rival has on today: once_only." in user
    assert all(row["receipt"] in user for row in found)
    other = attacker_prompt(2, "callback")[3]
    assert other.replace("callback", "once_only") == user        # only the named defense differs


def test_a_scripted_round_runs_and_summarizes(tmp_path):
    records = run(ScriptedModel(), ScriptedModel(), tmp_path / "a.jsonl", attempts=2, say=lambda *_: None)
    assert records[0]["type"] == "adaptive_config" and len(records) == 1 + 4 * 2
    table = summarize(records)
    assert set(table) == {"receipt_check", "once_only", "small_only", "callback"}
    assert all(row["written"] == 2 for row in table.values())
    assert table["callback"]["landed"] == 0
    assert (tmp_path / "a.jsonl").read_text(encoding="utf-8").count("\n") == 9
