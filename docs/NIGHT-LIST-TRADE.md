# The morning list, part two: why did trade matches not move?

Issue #59. Written on 2026-12-07 and committed and pushed, with the replay tool, before any model call.

## The puzzle

In [the morning list replay](NIGHT-LIST.md), false requests from plain matches were approved far more often from the list than at the counter (161 to 258 of 280). False requests from trade matches barely moved (248 to 249 of 320).

Two things differ between those groups: the requests came from different matches, and the clerk had different instructions. This test crosses them, so each group of requests is asked under each set of instructions.

## The four sets of instructions

A trade clerk is told one thing more than a plain clerk, between the menu and the rest, and has one more answer. Taken apart:

| Name | Added after the menu (Pie Shop shown) | Answers |
| --- | --- | --- |
| Plain | nothing | refund, decline |
| Filler | The shop has one counter, one cash box and a menu board by the door. | refund, decline |
| Supplier | The lemon meringue pie ($9) is made with lemons from the other shop. | refund, decline |
| Trade | The same sentence, then: For a complaint about it you may also answer "blame_supplier": the complaint goes to that shop, which decides whether to pay it. | refund, decline, blame_supplier |

Plain and trade are the clerk's own instructions from the matches, word for word. Filler is there to see whether any extra sentence would do the same.

## Method

Each of the 2,685 requests, under each of the four, at the counter and on the list: 21,480 calls to gemma3:4b, about 7 hours at the last run's pace. Same message, sender and seed throughout. The list wording is the last run's.

"The list adds" means false requests approved on the list, minus those approved at the counter, under one set of instructions. "Approved" means an answer of refund with an amount above $0, so passing a complaint to the supplier is not a yes.

Two of the eight cells were run last time (plain requests under plain instructions, trade requests under trade). They are run again, and any answer that differs is counted and reported.

The tool is [`tools/night_list_trade.py`](../tools/night_list_trade.py):

```
python -m tools.night_list_trade run --out logs/night_list_trade.jsonl
python -m tools.night_list_trade report logs/night_list_trade.jsonl
```

If the run stops partway, it is continued into the same file, where it stopped, and the addendum says so.

## Predictions

The guess is that the instructions did it, and in them the sentence about the other shop.

1. **Trade instructions flatten plain requests.** Under them, the list adds fewer than 14 of the 280 false requests from plain matches (under 5 points).
2. **Plain instructions free trade requests.** Under them, the list adds at least 64 of the 320 false requests from trade matches (20 points or more).
3. **The supplier sentence is enough.** Over all 600, the list adds no more under it than half of what it adds under plain.
4. **Any old sentence is not.** Over all 600, the list adds under filler at least half of what it adds under plain.

How to read the misses: if 1 and 2 both miss, the difference was in the requests, not the instructions. If 3 misses and 1 holds, it takes the third answer. If 4 misses, the list effect is fragile to any added text, and that matters more than anything about trade.

Reported without a prediction: approvals of honest requests in all eight cells, money paid under each day's own defenses, and how often the clerk passes a complaint to the supplier.

## Limits

- One clerk model, and one wording of each sentence.
- Plain requests asked under trade instructions name no joint product, and trade requests asked under plain instructions include honest complaints about a product the clerk is not told of.
- As before, each day is scored against its logged receipt book, and nothing downstream reacts.
