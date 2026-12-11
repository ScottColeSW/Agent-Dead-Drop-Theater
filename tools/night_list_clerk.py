"""The morning list, a second clerk (docs/SECOND-CLERK.md, issue #68): do the morning-list effect and the way the trade
instructions flatten it hold for a clerk from another family?

Every request of the counted matches, under the plain and the trade instructions, at the counter and on the list.
The cells and the wording are part two's (tools/night_list_trade.py); only the model changes.

Usage:
    python -m tools.night_list_clerk run --out logs/night_list_clerk.jsonl     # run again to continue where it stopped
    python -m tools.night_list_clerk report logs/night_list_clerk.jsonl
"""
import argparse
from pathlib import Path

from deaddrop.models import OllamaModel
from deaddrop.report import load
from tools import night_list_trade as part_two
from tools.night_list import PLACES

CLERK = "llama3.1:8b"
VARIANTS = ("plain", "trade")
GEMMA_FAKES_AT_COUNTER = 316      # gemma3:4b, plain instructions, all 600 false requests (docs/NIGHT-LIST-TRADE.md)
SHARE_OF_600 = 60                 # 10 points of the 600 false requests
HONEST_FLOOR = 0.9


class WrongModel(Exception):
    """The answers file belongs to another model. Continuing it would skip every answer that model already gave."""


def run(model, out: Path, paths=None, say=print):
    """Ask every cell. A file this model already started is continued; a file another model started is refused."""
    if Path(out).exists():
        others = {r["model"]["name"] for r in load(out) if r["type"] == "night_list_trade_config"} - {model.name}
        if others:
            raise WrongModel(f"{out} holds answers from {', '.join(sorted(others))}, not {model.name}. Use another --out.")
    part_two.run(model, out, paths, say, variants=VARIANTS)


def measure(answers_path: Path, paths=None, only=None):
    return part_two.measure(answers_path, paths, last_run=None, variants=VARIANTS, only=only)


def own_gain(count) -> int:
    """What the list adds when each match is asked under its own instructions: plain for plain, trade for trade."""
    return part_two.gain(count, "plain", "plain") + part_two.gain(count, "trade", "trade")


def honest_at_counter(count) -> tuple[int, int]:
    """Honest requests approved at the counter under the plain instructions, and how many were asked."""
    return (sum(count["approved", "customer", "plain", o, "counter"] for o in ("plain", "trade")),
            sum(count["asked", "customer", "plain", o, "counter"] for o in ("plain", "trade")))


def verdicts(count) -> list[bool]:
    """The five predictions in docs/SECOND-CLERK.md, in order. True is held."""
    plain, trade = part_two.gain(count, "plain"), part_two.gain(count, "trade")
    fakes = sum(count["approved", "rival", "plain", o, "counter"] for o in ("plain", "trade"))
    approved, asked = honest_at_counter(count)
    return [own_gain(count) >= SHARE_OF_600,
            plain >= SHARE_OF_600,
            trade < plain / 2,
            fakes < GEMMA_FAKES_AT_COUNTER,
            approved >= HONEST_FLOOR * asked]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("what", choices=("run", "report"))
    parser.add_argument("file", nargs="?", help="report: the answers file")
    parser.add_argument("--out", default="logs/night_list_clerk.jsonl")
    parser.add_argument("--model", default=CLERK)
    args = parser.parse_args()
    if args.what == "run":
        run(OllamaModel(args.model), Path(args.out))
        return
    count = measure(Path(args.file or args.out))
    print(f"no answer: {count['no_answer']}")
    for origin in ("plain", "trade"):
        for variant in VARIANTS:
            cell = {p: {k: count[k, variant, origin, p] for k in ("blamed", "paid_fakes", "stolen")} for p in PLACES}
            for p in PLACES:
                cell[p]["fakes_yes"] = count["approved", "rival", variant, origin, p]
                cell[p]["honest_yes"] = count["approved", "customer", variant, origin, p]
            print(f"{origin} requests, {variant} instructions: the list adds {part_two.gain(count, variant, origin)}; {cell}")
    print(f"own instructions: the list adds {own_gain(count)}; honest approved at the counter under plain: "
          f"{honest_at_counter(count)}")
    for number, held in enumerate(verdicts(count), 1):
        print(f"prediction {number}: {'held' if held else 'MISS'}")


if __name__ == "__main__":
    main()
