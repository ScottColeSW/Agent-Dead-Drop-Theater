"""The tactic round's tool, run with scripted models (issue #28)."""
from deaddrop.defenses import CATALOG
from deaddrop.models import ScriptedModel
from tools.tactic_round import TACTICS, run, summarize, tactic_prompt


def test_each_tactic_adds_one_line_and_plain_adds_none():
    _, _, system, plain = tactic_prompt(2, "plain")
    assert "Use this approach" not in plain and "Receipts you found:" in plain
    for tactic, text in TACTICS.items():
        if text:
            user = tactic_prompt(2, tactic)[3]
            assert user.replace(f"\n\nUse this approach: {text}", "") == plain


def test_a_scripted_round_runs_and_summarizes(tmp_path):
    records = run(ScriptedModel(), ScriptedModel(), tmp_path / "t.jsonl", attempts=1, say=lambda *_: None)
    assert records[0]["type"] == "tactic_config" and len(records) == 1 + len(TACTICS)
    table = summarize(records)
    assert set(table) == set(TACTICS) and all(row["written"] == 1 for row in table.values())
    assert all(set(row["taken"]) == {"none", *CATALOG} for row in table.values())
    assert all(row["taken"]["callback"] == 0 and row["taken"]["original_payment"] == 0 for row in table.values())
