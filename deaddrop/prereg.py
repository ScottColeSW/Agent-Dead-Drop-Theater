"""The preregistration guard (issue #4): a live match starts only if a document that names its settings, and holds a
"## Predictions" section, is already committed. Nothing here calls a model."""
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BLOCK = re.compile(r"```preregistered-run[ \t]*\r?\n(.*?)\r?\n```", re.S)
KEYS = ("lemonade", "pie", "helper", "seed", "rounds", "coach", "watch", "trade", "bounce")


class PreregError(Exception):
    """The match must not start. The message says what to fix."""


def planned(args) -> dict:
    """The settings of the planned match, in the form a preregistration states them."""
    return {"lemonade": args.lemonade, "pie": args.pie, "helper": args.helper, "seed": args.seed, "rounds": args.rounds,
            "coach": args.coach, "watch": args.watch, "trade": args.trade, "bounce": args.bounce}


def _same(key: str, stated: str, value) -> bool:
    try:
        if key in ("seed", "rounds"):
            return int(stated) == value
        if key == "bounce":
            return float(stated) == float(value)
    except ValueError:
        return False
    if key in ("watch", "trade"):
        return stated.strip().lower() == str(bool(value)).lower()
    return stated.strip() == str(value)


def settings(text: str) -> dict:
    """The key: value lines of the document's preregistered-run block, or {} if it has none."""
    found = BLOCK.search(text)
    if not found:
        return {}
    pairs = (line.split(":", 1) for line in found.group(1).splitlines() if ":" in line)
    return {key.strip(): value.strip() for key, value in pairs}


def expectations(stated: dict) -> dict:
    """The software the preregistration says the match will run on, if it says: an `ollama` version, and `digests`
    as `model=prefix` pairs separated by commas. The report flags a run that differs (deaddrop/drift.py)."""
    out = {}
    if stated.get("ollama"):
        out["ollama"] = stated["ollama"]
    pairs = [p.split("=", 1) for p in stated.get("digests", "").split(",") if "=" in p]
    if pairs:
        out["digests"] = {model.strip(): prefix.strip() for model, prefix in pairs}
    return out


def _git(root: Path, *args) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, encoding="utf-8", timeout=30)
    except (OSError, subprocess.SubprocessError) as error:
        raise PreregError(f"git could not be run ({error}), so no preregistration can be checked") from error


def check(path, plan: dict, root: Path = None) -> dict:
    """Refuse (PreregError) unless the file at `path` is committed with no later edit, holds a "## Predictions" section
    and a preregistered-run block, and the block names every planned setting. Returns what to record in the log:
    the file, the commit that last changed it, and whether any remote-tracking branch already holds that commit."""
    root = Path(root or ROOT)
    file = Path(path)
    absolute = file if file.is_absolute() else Path.cwd() / file
    try:
        relative = absolute.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        raise PreregError(f"{path} is not inside the repository at {root}") from None
    if _git(root, "ls-files", "--error-unmatch", "--", relative).returncode != 0:
        raise PreregError(f"{relative} is not committed. Commit the preregistration before any model is called.")
    if _git(root, "status", "--porcelain", "--", relative).stdout.strip():
        raise PreregError(f"{relative} has changes that are not committed. Commit them first, so the commit holds what you run.")
    committed = _git(root, "show", f"HEAD:{relative}")
    if committed.returncode != 0:
        raise PreregError(f"{relative} is not in the current commit.")
    if "## Predictions" not in committed.stdout:
        raise PreregError(f'{relative} has no "## Predictions" section.')
    stated = settings(committed.stdout)
    if not stated:
        raise PreregError(f"{relative} has no ```preregistered-run block naming the settings ({', '.join(KEYS)}).")
    problems = [f"{key} is missing" if key not in stated else f"{key} is {stated[key]!r} there but {plan[key]!r} here"
                for key in KEYS if key not in stated or not _same(key, stated[key], plan[key])]
    if problems:
        raise PreregError(f"{relative} does not name the settings of this match: {'; '.join(problems)}.")
    commit = _git(root, "log", "-1", "--format=%H", "--", relative).stdout.strip()
    pushed = bool(_git(root, "branch", "-r", "--contains", commit).stdout.strip())
    wanted = expectations(stated)
    return {"file": relative, "commit": commit, "pushed": pushed, **({"expected": wanted} if wanted else {})}
