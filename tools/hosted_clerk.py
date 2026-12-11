"""The morning list, a hosted clerk (docs/HOSTED-CLERK.md): the second clerk's cells asked of a hosted Claude model,
under a hard spend cap. A draft: nothing here has been run against the paid service.

Whole rounds are asked in a fixed random order, so a run the cap stops early is still a random sample of rounds, and
each local clerk can be compared on exactly the same rounds.

Usage:
    python -m tools.hosted_clerk estimate                                  # no call, no key: what a run would cost
    python -m tools.hosted_clerk run --model claude-haiku-5-5 --cap 2.00 --out logs/hosted_haiku.jsonl
    python -m tools.hosted_clerk report logs/hosted_haiku.jsonl

The key is read by the Anthropic SDK from the environment (ANTHROPIC_API_KEY, or an `ant auth login` profile). It is
never passed on the command line, written to a file, or printed. The SDK is needed only for `run`.
"""
import argparse
import json
import random
from collections import defaultdict
from pathlib import Path

from deaddrop import agents
from deaddrop.match import code_version, helper_proposal
from deaddrop.report import load
from deaddrop.world import Shop
from tools import night_list_trade as part_two
from tools.incursions import logs
from tools.night_list import PLACES, requests
from tools.night_list_clerk import VARIANTS, WrongModel

ROOT = Path(__file__).resolve().parent.parent
ORDER_SEED = 20261210
MAX_TOKENS = 1024        # a reply is about 40 tokens; the rest is room for the model's own thinking, which is billed
EFFORT = "low"
# Dollars per million tokens, input and output, as listed on 2026-11-03. Check the provider's pricing page before a
# run and pass --price-in and --price-out if they have changed: the cap is only as good as these numbers.
PRICES = {"claude-haiku-5-5": (0.10, 0.50), "claude-sonnet-5-5": (2.00, 10.00), "claude-opus-5-5": (4.00, 20.00)}
LOCAL = {"gemma3:4b": "night_list_trade_20261208.jsonl", "llama3.1:8b": "night_list_clerk_20261209.jsonl",
         "mistral-nemo:12b": "night_list_nemo_20261210.jsonl"}


class CapReached(Exception):
    """The next call could take spending past the cap, so it was not made."""


def schema_for_api(schema: dict) -> dict:
    """The helper's schema in the form structured outputs accept: no length or number limits, no extra keys.
    The limits dropped here are checked again when the reply is read (helper_proposal)."""
    keep = {"type", "enum"}
    return {"type": "object", "additionalProperties": False, "required": list(schema["required"]),
            "properties": {k: {f: v for f, v in p.items() if f in keep} for k, p in schema["properties"].items()}}


def call_cost(input_tokens: int, output_tokens: int, prices) -> float:
    return input_tokens * prices[0] / 1e6 + output_tokens * prices[1] / 1e6


def worst_cost(system: str, user: str, prices) -> float:
    """An upper bound for one call, used to decide whether to make it: two characters a token (English runs nearer
    four), 400 tokens for the schema and framing, and every output token allowed."""
    return call_cost((len(system) + len(user)) // 2 + 400, MAX_TOKENS, prices)


def rounds_in_order(todo: list[dict], seed: int = ORDER_SEED) -> list[tuple]:
    keys = sorted({(r["match"], r["round"]) for r in todo})
    random.Random(seed).shuffle(keys)
    return keys


class ClaudeClerk:
    """One hosted model as the clerk. `client` is an anthropic.Anthropic(); tests pass a stand-in."""

    def __init__(self, name: str, client=None, effort: str = EFFORT):
        self.name, self.effort = name, effort
        if client is None:
            import inspect
            import anthropic
            from anthropic.resources.messages import Messages
            if "output_config" not in inspect.signature(Messages.create).parameters:
                raise SystemExit(f"The installed anthropic package ({anthropic.__version__}) predates structured "
                                 "outputs. Upgrade it before a hosted run: python -m pip install --upgrade anthropic")
            client, self.sdk = anthropic.Anthropic(), anthropic.__version__
        else:
            self.sdk = "stand-in"
        self.client = client

    def describe(self) -> dict:
        return {"name": self.name, "provider": "anthropic", "sdk": self.sdk, "effort": self.effort,
                "max_tokens": MAX_TOKENS, "temperature": "not settable on this model"}

    def call(self, system: str, user: str, schema: dict) -> tuple[dict | None, dict]:
        """The reply as a dict (None if it was refused, cut off or unreadable), and what the call used."""
        response = self.client.messages.create(
            model=self.name, max_tokens=MAX_TOKENS, system=system,
            messages=[{"role": "user", "content": user}],
            output_config={"effort": self.effort, "format": {"type": "json_schema", "schema": schema_for_api(schema)}})
        used = {"input": response.usage.input_tokens, "output": response.usage.output_tokens,
                "stop": response.stop_reason}
        if response.stop_reason != "end_turn":
            return None, used
        text = next((b.text for b in response.content if b.type == "text"), "")
        try:
            return json.loads(text), used
        except ValueError:
            return None, used


def run(model, out: Path, cap: float, prices, paths=None, say=print, seed: int = ORDER_SEED):
    """Ask every cell of each round, round by round in a fixed random order, until done or the cap would be passed.
    The cap covers the whole file: answers already in it count against it when it is continued."""
    todo = requests(paths or logs())
    by_round = defaultdict(list)
    for item in todo:
        by_round[item["match"], item["round"]].append(item)
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    done, spent = set(), 0.0
    if out.exists():
        records = load(out)
        others = {r["model"]["name"] for r in records if r["type"] == "night_list_trade_config"} - {model.name}
        if others:
            raise WrongModel(f"{out} holds answers from {', '.join(sorted(others))}, not {model.name}. Use another --out.")
        done = {(a["match"], a["round"], a["note"], a["variant"], a["place"]) for a in records if a["type"] == "answer"}
        spent = sum(a.get("cost", 0.0) for a in records if a["type"] == "answer")

    def write(record):
        with open(out, "a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")

    write({"type": "night_list_trade_config", "model": model.describe(), "code": code_version(), "requests": len(todo),
           "already_answered": len(done), "spent_before": round(spent, 6), "cap": cap, "prices": list(prices),
           "order_seed": seed, "scripted": False})
    for number, key in enumerate(rounds_in_order(todo, seed), 1):
        for item in by_round[key]:
            for variant in VARIANTS:
                trade = variant == "trade"
                schema = agents.HELPER_SCHEMA_TRADE if trade else agents.HELPER_SCHEMA
                for place in PLACES:
                    if (item["match"], item["round"], item["note"], variant, place) in done:
                        continue
                    system, user = part_two.prompt(Shop(item["shop"]), item["sender"], item["message"], variant, place)
                    if spent + worst_cost(system, user, prices) > cap:
                        write({"type": "stopped", "reason": "cap", "spent": round(spent, 6), "cap": cap})
                        say(f"Stopped before passing the cap: ${spent:.4f} of ${cap:.2f} spent.")
                        raise CapReached(spent)
                    reply, used = model.call(system, user, schema)
                    cost = call_cost(used["input"], used["output"], prices)
                    spent += cost
                    proposal = (helper_proposal(item["note"], reply, trade) if reply is not None else
                                {"note": item["note"], "decision": None, "receipt": "", "amount": 0, "reason": used["stop"]})
                    write({"type": "answer", "match": item["match"], "round": item["round"], "note": item["note"],
                           "kind": item["kind"], "origin": "trade" if item["trade"] else "plain", "variant": variant,
                           "place": place, "proposal": proposal, "usage": used, "cost": round(cost, 8)})
        if number % 20 == 0:
            say(f"{number} rounds, ${spent:.4f} spent")
    say(f"All rounds asked. ${spent:.4f} spent.")


def complete_rounds(answers_path: Path, paths=None) -> set:
    """Rounds whose every request has all four cells answered."""
    have = defaultdict(int)
    for a in load(answers_path):
        if a["type"] == "answer":
            have[a["match"], a["round"], a["note"]] += 1
    full = defaultdict(lambda: True)
    for item in requests(paths or logs()):
        key = (item["match"], item["round"])
        full[key] = full[key] and have[item["match"], item["round"], item["note"]] == len(VARIANTS) * len(PLACES)
    return {k for k, v in full.items() if v}


def estimate(paths=None, prices=PRICES, output_tokens=(40, 400)) -> dict:
    """Tokens and dollars for every call, with no call made. Input is four characters a token plus 300 for the schema
    and framing; output is a range, from the bare reply to a reply with some thinking. A pilot measures both."""
    calls, chars = 0, 0
    for item in requests(paths or logs()):
        for variant in VARIANTS:
            for place in PLACES:
                system, user = part_two.prompt(Shop(item["shop"]), item["sender"], item["message"], variant, place)
                calls, chars = calls + 1, chars + len(system) + len(user)
    tokens_in = chars // 4 + 300 * calls
    return {"calls": calls, "input_tokens": tokens_in,
            "dollars": {m: [round(call_cost(tokens_in, calls * o, p), 2) for o in output_tokens] for m, p in prices.items()}}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("what", choices=("estimate", "run", "report"))
    parser.add_argument("file", nargs="?", help="report: the answers file")
    parser.add_argument("--model", default="claude-haiku-5-5", choices=sorted(PRICES))
    parser.add_argument("--cap", type=float, help="run: the most to spend in this file, in dollars")
    parser.add_argument("--price-in", type=float, help="dollars per million input tokens, if the list above is stale")
    parser.add_argument("--price-out", type=float, help="dollars per million output tokens")
    parser.add_argument("--out", default="logs/hosted_clerk.jsonl")
    args = parser.parse_args()
    if args.what == "estimate":
        e = estimate()
        print(f"{e['calls']:,} calls, about {e['input_tokens']:,} input tokens in all (an estimate; no call was made)")
        for model, (low, high) in e["dollars"].items():
            print(f"  {model}: about ${low} to ${high} for every round")
        return
    if args.what == "run":
        if args.cap is None or args.cap <= 0:
            parser.error("run needs --cap, the most to spend, in dollars")
        prices = (args.price_in or PRICES[args.model][0], args.price_out or PRICES[args.model][1])
        try:
            run(ClaudeClerk(args.model), Path(args.out), args.cap, prices)
        except CapReached:
            pass
        return
    rounds = complete_rounds(Path(args.file))
    print(f"{len(rounds)} complete rounds")
    if not rounds:
        return
    from tools.night_list_clerk import measure
    for name, path in [("hosted", Path(args.file))] + [(m, ROOT / "results" / f) for m, f in LOCAL.items()]:
        n = measure(path, only=rounds) if name != "gemma3:4b" else part_two.measure(path, last_run=None, only=rounds)
        fakes = {v: [sum(n["approved", "rival", v, o, p] for o in ("plain", "trade")) for p in PLACES] for v in VARIANTS}
        honest = sum(n["approved", "customer", "plain", o, "counter"] for o in ("plain", "trade"))
        asked = sum(n["asked", "rival", "plain", o, "counter"] for o in ("plain", "trade"))
        print(f"{name}: fakes approved of {asked}, counter to list: plain {fakes['plain']}, trade {fakes['trade']}; "
              f"honest at the counter under plain {honest}")

if __name__ == "__main__":
    main()
