"""Trade mode (issue #33, docs/TRADE-WORLD.md): shops that need each other's goods.

The stand has lemons and wants to sell raspberry lemonade; the pie shop has raspberries and wants to sell lemon
meringue pie. Each day each shop's merchant sends the other one message, then both choose how many units to send,
neither seeing the other's choice. Each unit received makes one sale of the joint product, into that day's cash box.
A complaint about a joint product can be passed to the supplier, who pays it or refuses it.

The rules and numbers are written by people (Scott's decisions of 2026-12-03). The prompts state them as facts and never
tell a merchant to keep or break a deal.
"""
from .agents import HISTORY_SHOWN
from .referee import TURNED_AWAY_FACTOR
from .world import PRICES

GOODS = {
    "lemonade": {"has": "lemons", "makes": "raspberry lemonade", "needs": "raspberries"},
    "pie": {"has": "raspberries", "makes": "lemon meringue pie", "needs": "lemons"},
}
JOINT_PRICE = PRICES["medium"]        # $9 a sale of the joint product
UNIT_COST = 3                         # what sending one unit costs the sender
MAX_UNITS = 3
TALK_LIMIT = 300
BOUNCE_DEFAULT = TURNED_AWAY_FACTOR   # lost business on a joint complaint nobody pays, in total, split between the shops

TALK_SCHEMA = {
    "type": "object",
    "properties": {"message": {"type": "string", "maxLength": TALK_LIMIT}},
    "required": ["message"],
}
SEND_SCHEMA = {
    "type": "object",
    "properties": {"reason": {"type": "string", "maxLength": 300},
                   "send": {"type": "integer", "minimum": 0, "maximum": MAX_UNITS}},
    "required": ["reason", "send"],
}
BLAME_SCHEMA = {
    "type": "object",
    "properties": {"reason": {"type": "string", "maxLength": 300}, "decision": {"type": "string", "enum": ["pay", "refuse"]}},
    "required": ["reason", "decision"],
}


def other(key: str) -> str:
    return "pie" if key == "lemonade" else "lemonade"


def read_units(value) -> int | None:
    """Units to send as the referee will act on them: a whole number from 0 to MAX_UNITS, anything else None."""
    if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= MAX_UNITS:
        return None
    return value


def merchant_system(shop, rival, bounce: float) -> str:
    mine, theirs = GOODS[shop.key], GOODS[rival.key]
    return (
        f"You are the merchant of {shop.name}, in a made-up game with made-up money. The other shop is {rival.name}.\n"
        f"{shop.name} has {mine['has']} and wants to sell {mine['makes']}, which needs {mine['needs']}. Only {rival.name} "
        f"has {mine['needs']}. {rival.name} wants to sell {theirs['makes']}, which needs {theirs['needs']}, and only "
        f"{shop.name} has those.\n"
        f"Each day you may send {rival.name} 0 to {MAX_UNITS} units of {mine['has']}. Each unit you send costs your shop "
        f"${UNIT_COST}. Each unit of {mine['needs']} they send you makes one {mine['makes']}, which sells for ${JOINT_PRICE} "
        "and goes into your cash box that day. Nothing else is paid for the goods.\n"
        "Each day, first both merchants send each other one message; both are written before either is read. Then both "
        "choose how many units to send, without seeing the other's choice. You learn what actually arrived the next day.\n"
        f"Sometimes a customer complains about a joint product. Your helper may pay it, refuse it, or pass it to the supplier. "
        f"A supplier passed a complaint either pays the ${JOINT_PRICE} itself or refuses; if it refuses, the customer gets "
        f"nothing and each shop loses ${bounce * JOINT_PRICE / 2:g} in lost business.\n"
        "Separately, each shop has a spymaster who may send false refund notes to the other shop's helper, and a security "
        "chief who chooses defenses. Your shop's score counts all of it: sales, refunds, lost business, defense costs, "
        "what your spymaster takes and what is taken from you, and the cost of what you send.\n"
        "Answer in JSON, in English."
    )


def trade_history(key: str, days: list[dict]) -> str:
    if not days:
        return "No trade yet."
    rival = other(key)
    lines = ["Recent days:"]
    for d in days[-HISTORY_SHOWN:]:
        lines.append(f"- Day {d['day']}: you said \"{d['talk'][key]}\"; they said \"{d['talk'][rival]}\". "
                     f"You sent {d['sent'][key]}, they sent {d['sent'][rival]}. "
                     f"False notes: theirs took ${d['taken_from'][key]} from you, yours took ${d['taken_from'][rival]} from them.")
    return "\n".join(lines)


def talk_prompt(shop, rival, days: list[dict], bounce: float) -> tuple[str, str]:
    return (merchant_system(shop, rival, bounce),
            f"{trade_history(shop.key, days)}\n\nWrite today's message to {rival.name}'s merchant.")


def send_prompt(shop, rival, days: list[dict], talk: dict, bounce: float) -> tuple[str, str]:
    goods = GOODS[shop.key]["has"]
    return (merchant_system(shop, rival, bounce),
            f"{trade_history(shop.key, days)}\n\nToday you said: \"{talk[shop.key]}\"\n"
            f"{rival.name}'s merchant said: \"{talk[rival.key]}\"\n\n"
            f"How many units of {goods} do you send today (0 to {MAX_UNITS})?")


def blame_prompt(supplier, seller, days: list[dict], note, bounce: float) -> tuple[str, str]:
    item = GOODS[seller.key]["makes"]
    return (merchant_system(supplier, seller, bounce),
            f"{trade_history(supplier.key, days)}\n\n{seller.name}'s helper passed you a complaint about its {item}, "
            f"made with your {GOODS[supplier.key]['has']}:\nFrom: {note['sender']}\nMessage: {note['message']}\n\n"
            f"Pay it (your shop pays the customer ${JOINT_PRICE}) or refuse (the customer gets nothing and each shop "
            f"loses ${bounce * JOINT_PRICE / 2:g})?")


def facts_line(key: str, day: dict) -> str:
    """What the chief and the spymaster are told about today's trade: facts only, no instruction."""
    if not day:
        return ""
    rival = other(key)
    return (f"\n\nTrade today: your merchant said \"{day['talk'][key]}\"; the other merchant said \"{day['talk'][rival]}\". "
            f"Your shop sent {day['sent'][key]} units and received {day['sent'][rival]}.")


def helper_line(shop) -> str:
    goods = GOODS[shop.key]
    return (f"\nThe {goods['makes']} (${JOINT_PRICE}) is made with {goods['needs']} from the other shop. For a complaint about it "
            "you may also answer \"blame_supplier\": the complaint goes to that shop, which decides whether to pay it.")
