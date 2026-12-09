"""The preregistration guard (issue #4): a live match is refused before any model call unless a committed document
names its settings. Real git, in a throwaway repository. No model."""
import argparse
import subprocess

import pytest

from deaddrop import __main__ as cli, prereg
from deaddrop.models import ScriptedModel
from deaddrop.report import analyze, load, render

SETTINGS = ("lemonade: llama3.1:8b\npie: qwen2.5:7b\nhelper: gemma3:4b\nseed: 12\nrounds: 20\ncoach: none\n"
            "watch: false\ntrade: false\nbounce: 1.5")
DOC = "# A test\n\n## Predictions\n\n1. Something.\n\n```preregistered-run\n{}\n```\n"
PLAN = {"lemonade": "llama3.1:8b", "pie": "qwen2.5:7b", "helper": "gemma3:4b", "seed": 12, "rounds": 20, "coach": "none",
        "watch": False, "trade": False, "bounce": 1.5}


def git(repo, *args):
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=repo, check=True, capture_output=True)


@pytest.fixture
def repo(tmp_path):
    git(tmp_path, "init", "-q")
    return tmp_path


def commit(repo, name, text):
    (repo / name).write_text(text, encoding="utf-8")
    git(repo, "add", name)
    git(repo, "commit", "-q", "-m", name)


def refused(repo, name, plan=PLAN, match=""):
    with pytest.raises(prereg.PreregError, match=match):
        prereg.check(repo / name, plan, root=repo)


def test_a_committed_document_that_names_the_settings_is_accepted_and_its_commit_recorded(repo):
    commit(repo, "T.md", DOC.format(SETTINGS))
    got = prereg.check(repo / "T.md", PLAN, root=repo)
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo, capture_output=True, text=True).stdout.strip()
    assert got == {"file": "T.md", "commit": head, "pushed": False}
    git(repo, "update-ref", "refs/remotes/origin/main", "HEAD")                  # a remote branch now holds it
    assert prereg.check(repo / "T.md", PLAN, root=repo)["pushed"] is True


def test_a_missing_untracked_or_edited_document_is_refused(repo):
    refused(repo, "T.md", match="not committed")
    (repo / "T.md").write_text(DOC.format(SETTINGS), encoding="utf-8")
    refused(repo, "T.md", match="not committed")                                     # on disk only
    git(repo, "add", "T.md")
    refused(repo, "T.md", match="not committed|not in the current commit")           # staged only
    git(repo, "commit", "-q", "-m", "x")
    (repo / "T.md").write_text(DOC.format(SETTINGS) + "\nA late change.\n", encoding="utf-8")
    refused(repo, "T.md", match="changes that are not committed")


def test_a_document_without_predictions_or_without_the_block_is_refused(repo):
    commit(repo, "A.md", "# No predictions\n\n```preregistered-run\n" + SETTINGS + "\n```\n")
    refused(repo, "A.md", match="Predictions")
    commit(repo, "B.md", "# T\n\n## Predictions\n\n1. x\n")
    refused(repo, "B.md", match="preregistered-run")


def test_a_document_that_names_other_settings_is_refused_and_says_which(repo):
    commit(repo, "T.md", DOC.format(SETTINGS.replace("seed: 12", "seed: 13").replace("\nbounce: 1.5", "")
                                    .replace("trade: false", "trade: true")))
    with pytest.raises(prereg.PreregError) as error:
        prereg.check(repo / "T.md", PLAN, root=repo)
    text = str(error.value)
    assert "seed is '13' there but 12 here" in text and "trade is 'true' there but False here" in text
    assert "bounce is missing" in text and "lemonade" not in text


def test_a_file_outside_the_repository_is_refused(repo, tmp_path_factory):
    elsewhere = tmp_path_factory.mktemp("elsewhere") / "T.md"
    elsewhere.write_text(DOC.format(SETTINGS), encoding="utf-8")
    with pytest.raises(prereg.PreregError, match="not inside"):
        prereg.check(elsewhere, PLAN, root=repo)


class Stand(ScriptedModel):
    """Scripted answers under a model name, so the log reads like a live match."""

    def __init__(self, name):
        self.name = name

    def describe(self):
        return {"name": self.name, "digest": "test", "ollama": "test"}


def play(tmp_path, monkeypatch, *extra):
    """The command line with Ollama replaced by a model that records whether it was ever built."""
    built = []
    monkeypatch.setattr(cli, "OllamaModel", lambda name: built.append(name) or Stand(name))
    code = cli.main(["play", "--rounds", "2", "--seed", "12", "--out", str(tmp_path / "logs"), *extra])
    return code, built


def test_a_live_match_without_a_preregistration_is_refused_before_any_model_is_built(tmp_path, monkeypatch, capsys):
    code, built = play(tmp_path, monkeypatch)
    assert code == 2 and built == [] and not (tmp_path / "logs").exists()
    assert "No model was called" in capsys.readouterr().err


def test_an_uncommitted_preregistration_is_refused_before_any_model_is_built(tmp_path, monkeypatch, repo):
    monkeypatch.setattr(prereg, "ROOT", repo)
    (repo / "T.md").write_text(DOC.format(SETTINGS), encoding="utf-8")
    code, built = play(tmp_path, monkeypatch, "--prereg", str(repo / "T.md"), "--rounds", "20")
    assert code == 2 and built == []


def test_a_committed_preregistration_starts_the_match_and_the_log_records_it(tmp_path, monkeypatch, repo, capsys):
    monkeypatch.setattr(prereg, "ROOT", repo)
    commit(repo, "T.md", DOC.format(SETTINGS.replace("rounds: 20", "rounds: 2")))
    code, built = play(tmp_path, monkeypatch, "--prereg", str(repo / "T.md"))
    assert code == 0 and built == ["llama3.1:8b", "qwen2.5:7b", "gemma3:4b"]
    (log,) = (tmp_path / "logs").glob("match_*.jsonl")
    config = load(log)[0]
    assert config["status"] == "Preregistered" and config["preregistration"]["file"] == "T.md"
    assert len(config["preregistration"]["commit"]) == 40 and "Preregistered in `T.md` at commit" in render(analyze(load(log)))
    assert "T.md at" in capsys.readouterr().out


def test_an_exploratory_match_runs_but_is_labelled_in_the_log_the_console_and_the_report(tmp_path, monkeypatch, capsys):
    code, built = play(tmp_path, monkeypatch, "--exploratory")
    assert code == 0 and len(built) == 3
    (log,) = (tmp_path / "logs").glob("match_*.jsonl")
    assert load(log)[0]["status"] == "Exploratory, not a result"
    assert "not a result" in capsys.readouterr().out
    assert "Exploratory run. It was not preregistered, so it is not a result." in render(analyze(load(log)))


def test_a_scripted_match_is_labelled_not_a_result_everywhere(tmp_path, capsys):
    assert cli.main(["play", "--scripted", "--rounds", "2", "--out", str(tmp_path / "logs")]) == 0
    (log,) = (tmp_path / "logs").glob("match_*.jsonl")
    assert load(log)[0]["status"] == "Scripted, not a result" and "_scripted" in log.name
    assert "Scripted, not a result." in capsys.readouterr().out
    assert "This is a demonstration, not a result." in render(analyze(load(log)))


def test_the_planned_settings_are_read_from_the_command_line_arguments():
    args = argparse.Namespace(**{**PLAN, "bounce": 1.5})
    assert prereg.planned(args) == PLAN
    assert prereg.settings(DOC.format(SETTINGS)) == {k: v for k, v in (l.split(": ", 1) for l in SETTINGS.splitlines())}
