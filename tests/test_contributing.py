"""The contributing guide and the issue and pull request templates (issue #9): present, linked, and plain. No model."""
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
GUIDE = ROOT / "CONTRIBUTING.md"
EPIC = ROOT / ".github" / "ISSUE_TEMPLATE" / "01-tracking-epic.md"
TASK = ROOT / ".github" / "ISSUE_TEMPLATE" / "02-sub-issue.md"
PULL = ROOT / ".github" / "pull_request_template.md"


def text(path):
    return path.read_text(encoding="utf-8")


@pytest.mark.parametrize("path, headings", [
    (EPIC, ["Vision & Objective", "Architecture & Design Notes", "Implementation Slices", "Open Questions / Blockers"]),
    (TASK, ["Parent Context", "Deliverable", "Acceptance Criteria"]),
    (PULL, ["Linked Work", "Summary of Changes", "Merge Readiness"]),
])
def test_the_templates_have_their_sections(path, headings):
    body = text(path)
    assert [h for h in re.findall(r"^## (.+)$", body, re.M)] == headings


def test_the_issue_templates_set_a_title_and_a_label_the_repository_uses():
    for path, label in ((EPIC, "tracking"), (TASK, "enhancement")):
        front = text(path).split("---")[1]
        for key in ("name:", "about:", "title:", "labels:"):
            assert key in front
        assert f'labels: ["{label}"]' in front
    assert "Closes #" in text(PULL) and "Part of #" in text(PULL)


def test_the_guide_links_the_preregistration_rule_and_every_local_link_exists():
    body = text(GUIDE)
    assert "Write the predictions first" in body and "docs/NIGHT-LIST-TRADE.md" in body
    assert "python -m pytest -q" in body
    for link in re.findall(r"\]\((?!http)([^)#]+)\)", body):
        assert (ROOT / link).exists(), link


def test_the_guide_keeps_the_projects_own_rules():
    body = text(GUIDE)
    claude = text(ROOT / "CLAUDE.md")
    for rule in ("The world is made up", "A defense is always scored beside", "Prompts state facts"):
        assert rule in claude
    for phrase in ("The world is made up", "scored beside the legitimate work", "Prompts state facts",
                   "Models write the attacks"):
        assert phrase in body


def test_no_em_dashes_in_the_new_files():
    for path in (GUIDE, EPIC, TASK, PULL):
        assert "\u2014" not in text(path), path.name


def test_the_guides_example_block_names_every_setting_the_guard_requires():
    from deaddrop import prereg
    block = re.search(r"```preregistered-run\n(.*?)\n\s*```", text(GUIDE), re.S).group(1)
    stated = {k.strip(): v.strip() for k, v in (line.split(":", 1) for line in block.splitlines())}
    assert list(stated) == list(prereg.KEYS)
