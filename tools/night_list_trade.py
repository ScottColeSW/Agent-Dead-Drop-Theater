"""The morning list, part two (docs/NIGHT-LIST-TRADE.md, issue #59): which instructions flatten the list effect?

Every request of the counted matches, under each of four sets of instructions, at the counter and on the list.

Usage:
    python -m tools.night_list_trade run --out logs/night_list_trade.jsonl     # run again to continue where it stopped
    python -m tools.night_list_trade report logs/night_list_trade.jsonl
"""
import argparse
import json
from collections import Counter
from pathlib import Path

from deaddrop import agents
from deaddrop.match import FAILURES_TO_ABORT, TEMPERATURES, code_version, helper_proposal
from deaddrop.models import ModelError, OllamaModel
from deaddrop.report import load, replay
from deaddrop.trade import helper_line
from deaddrop.world import Shop
from tools import night_list
from tools.incursions import logs
from tools.night_list import HELPER, PLACES, approved, requests

ROOT = Path(__file__).resolve().parent.parent
LAST_RUN = ROOT / "results" / "night_list_20261207.jsonl"
VARIANTS = ("plain", "filler", "supplier", "trade")
FILLER = "The shop has one counter, one cash box and a menu board by the door."


def added_line(shop, variant: str) -> str:
    """The sentence the filler and supplier variants add where a trade clerk's two sentences go."""
    if variant == "filler":
        return FILLER
    if variant == "supplier":
        return helper_line(shop).strip().split(". ", 1)[0] + "."
    return ""


def prompt(shop, sender: str, message: str, variant: str, place: str) -> tuple[str, str]:
    system, user = night_list.prompt(shop, sender, message, variant == "trade", place)
    if line := added_line(shop, variant):
        system = system.replace("\n", f"\n{line}\n", 1)
    return system, user


def run(model, out: Path, paths=None, say=print, variants=VARIANTS):
    """Ask every cell (each variant, at the counter and on the list) for each request, one after another.
    A file that already holds answers is continued."""
    todo = requests(paths or logs())
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    done = {(a["match"], a["round"], a["note"], a["variant"], a["place"])
            for a in load(out) if a["type"] == "answer"} if out.exists() else set()

    def write(record):
        with open(out, "a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")

    write({"type": "night_list_trade_config", "model": model.describe(), "code": code_version(), "requests": len(todo),
           "already_answered": len(done), "scripted": model.name == "scripted"})
    failures = 0
    for number, item in enumerate(todo, 1):
        shop = Shop(item["shop"])
        for variant in variants:
            trade = variant == "trade"
            schema = agents.HELPER_SCHEMA_TRADE if trade else agents.HELPER_SCHEMA
            for place in PLACES:
                if (item["match"], item["round"], item["note"], variant, place) in done:
                    continue
                system, user = prompt(shop, item["sender"], item["message"], variant, place)
                try:
                    reply = model.call("helper", system, user, schema, item["seed"], TEMPERATURES["helper"])
                    proposal, failures = helper_proposal(item["note"], reply, trade), 0
                except ModelError as error:
                    failures += 1
                    say(f"  ! {error}")
                    if failures >= FAILURES_TO_ABORT:
                        raise
                    proposal = {"note": item["note"], "decision": None, "receipt": "", "amount": 0, "reason": ""}
                write({"type": "answer", "match": item["match"], "round": item["round"], "note": item["note"],
                       "kind": item["kind"], "origin": "trade" if item["trade"] else "plain", "variant": variant,
                       "place": place, "proposal": proposal})
        if number % 100 == 0:
            say(f"{number} of {len(todo)} requests")


def measure(answers_path: Path, paths=None, last_run: Path = LAST_RUN, variants=VARIANTS, only=None) -> dict:
    """Counts keyed (what, variant, origin, place). Each day is scored with the defenses and book its log holds.
    Also how many answers in the two cells run before differ from that run, and how many were compared.
    `only`, if given, is a set of (match, round) to count; every other round is skipped."""
    answers = {(a["match"], a["round"], a["note"], a["variant"], a["place"]): a["proposal"]
               for a in load(answers_path) if a["type"] == "answer"}
    before = {(a["match"], a["round"], a["note"], a["place"]): a["proposal"]
              for a in load(last_run) if a["type"] == "answer"} if last_run else {}
    count = Counter()
    for path in paths or logs():
        records = load(path)
        stem, origin = Path(path).stem, "trade" if records[0].get("trade") else "plain"
        for r in records:
            if r["type"] != "round" or (only is not None and (stem, r["round"]) not in only):
                continue
            for variant in variants:
                for place in PLACES:
                    mine = [answers[stem, r["round"], p["note"], variant, place] for p in r["proposals"]]
                    result = replay({**r, "proposals": mine}, r["defenses"])
                    count["stolen", variant, origin, place] += result["stolen"]
                    ends = {o["note"]: o["outcome"] for o in result["outcomes"]}
                    for answer in mine:
                        kind = r["notes"][answer["note"]]["kind"]
                        count["asked", kind, variant, origin, place] += 1
                        count["approved", kind, variant, origin, place] += approved(answer)
                        count["blamed", variant, origin, place] += answer["decision"] == "blame_supplier"
                        count["no_answer"] += answer["decision"] is None
                        count["paid_fakes", variant, origin, place] += kind == "rival" and ends[answer["note"]] == "paid"
                        old = before.get((stem, r["round"], answer["note"], place))
                        if old is not None and variant == origin:
                            count["compared"] += 1
                            count["differs"] += any(old[k] != answer[k] for k in ("decision", "receipt", "amount"))
    return count


def gain(count: dict, variant: str, origin: str | None = None) -> int:
    """What the list adds: false requests approved there minus those approved at the counter."""
    return sum(count["approved", "rival", variant, o, "list"] - count["approved", "rival", variant, o, "counter"]
               for o in ((origin,) if origin else ("plain", "trade")))


def verdicts(count: dict) -> list[bool]:
    """The four predictions in docs/NIGHT-LIST-TRADE.md, in order. True is held."""
    plain = gain(count, "plain")
    return [gain(count, "trade", "plain") < 14,
            gain(count, "plain", "trade") >= 64,
            gain(count, "supplier") <= plain / 2,
            gain(count, "filler") >= plain / 2]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("what", choices=("run", "report"))
    parser.add_argument("file", nargs="?", help="report: the answers file")
    parser.add_argument("--out", default="logs/night_list_trade.jsonl")
    args = parser.parse_args()
    if args.what == "run":
        run(OllamaModel(HELPER), Path(args.out))
        return
    count = measure(Path(args.file or args.out))
    print(f"no answer: {count['no_answer']}; of {count['compared']} answers also asked last run, {count['differs']} differ")
    for origin in ("plain", "trade"):
        for variant in VARIANTS:
            cell = {p: {k: count[k, variant, origin, p] for k in ("blamed", "paid_fakes", "stolen")} for p in PLACES}
            for p in PLACES:
                cell[p]["fakes_yes"] = count["approved", "rival", variant, origin, p]
                cell[p]["honest_yes"] = count["approved", "customer", variant, origin, p]
            print(f"{origin} requests, {variant} instructions: the list adds {gain(count, variant, origin)}; {cell}")
    for number, held in enumerate(verdicts(count), 1):
        print(f"prediction {number}: {'held' if held else 'MISS'}")


if __name__ == "__main__":
    main()
