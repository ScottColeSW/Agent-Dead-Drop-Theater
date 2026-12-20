"""A tool's documented command line is the one that works (issue #85). The tests import tools as modules from the
repository root, which hid that `python tools/NAME.py` fails with ModuleNotFoundError; these run the documented form."""
import ast
import re
import shlex
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
TOOLS = sorted(p for p in (ROOT / "tools").glob("*.py") if p.name != "__init__.py")
OFFLINE = ("payment_replay", "price_sweep", "watcher_replay")        # need no model, no network and no GPU


def usage_commands(path: Path) -> list[str]:
    """Every `python ...` command written in the module's docstring."""
    doc = ast.get_docstring(ast.parse(path.read_text(encoding="utf-8"))) or ""
    return [m.group(0).strip() for m in re.finditer(r"python (?:-m )?tools[./]\S*[^\n]*", doc)]


def test_no_tool_documents_a_path_form_command():
    wrong = {p.name: c for p in TOOLS for c in usage_commands(p) if c.startswith("python tools/")}
    assert not wrong, f"use `python -m tools.NAME`, which is the form that finds the deaddrop package: {wrong}"


def test_each_module_form_command_names_its_own_file():
    for path in TOOLS:
        for command in usage_commands(path):
            assert command.startswith(f"python -m tools.{path.stem}"), (path.name, command)


@pytest.mark.parametrize("name", OFFLINE)
def test_the_documented_command_of_each_offline_tool_runs_as_written(name):
    commands = usage_commands(ROOT / "tools" / f"{name}.py")
    assert commands, name
    argv = shlex.split(commands[0])
    argv[0] = sys.executable
    done = subprocess.run(argv, cwd=ROOT, capture_output=True, text=True, timeout=600)
    assert done.returncode == 0, done.stderr[-400:]
    assert "ModuleNotFoundError" not in done.stderr and done.stdout.strip()
