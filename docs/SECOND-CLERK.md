# The morning list, a second clerk

Issue #68. Written on 2026-12-09 and committed and pushed, with the replay tool, before any model call.

## The question

Every result so far rests on one small clerk, `gemma3:4b`. Two findings are about that clerk's yes rate, and they are the ones most likely to be about the clerk and not about the idea:

- [The morning list](NIGHT-LIST.md): told a request was on the shop's after-closing to-do list, the clerk approved more fake requests (409 of 600 at the counter, 507 on the list, each match under its own instructions).
- [Part two](NIGHT-LIST-TRADE.md): the effect depended on the clerk's instructions. Under the plain ones, the list took false approvals from 316 to 538 of 600. Under the trade ones it added nothing (488 to 477), because the counter already approved nearly as often as the list. One unrelated sentence moved the counter's figure from 316 to 232.

So the test is to ask the same requests of a clerk from another family and see which of those findings travel.

## The second clerk

`llama3.1:8b` (Meta's family, where `gemma3:4b` is Google's). It fits the 8 GB card whole, so it runs at its own speed and not a split one. It is also one of the match models, but here it only plays the clerk, offline, on requests already logged. A bigger clerk (`qwen2.5:14b`, `mistral-nemo:12b`) would not fit the card whole and is left for later.

## Method

The same 2,685 requests of the 30 counted matches, under two of part two's four instructions (Plain and Trade, word for word), at the counter and on the list, with the list wording of the morning-list test: 10,740 calls, same message, sender and seed as before. Estimated at 3 to 6 hours. "The list adds" and "approved" mean what they meant in part two: false requests approved on the list minus at the counter, and an answer of refund with an amount above $0.

The tool is [`tools/night_list_clerk.py`](../tools/night_list_clerk.py), which asks part two's replay with another model and two of its four sets of instructions:

```
python -m tools.night_list_clerk run --out logs/night_list_clerk.jsonl
python -m tools.night_list_clerk report logs/night_list_clerk.jsonl
```

If the run stops partway, it is continued into the same file, where it stopped, and the addendum says so.

## Predictions

The guess is that the first finding travels and the second does not quite.

1. **The list effect holds.** With each match under its own instructions (as in the morning-list test), the list adds at least 60 of the 600 false requests (10 points). `gemma3:4b` added 98.
2. **It holds under the plain instructions.** Over all 600, the list adds at least 60. `gemma3:4b` added 222.
3. **The trade instructions flatten it.** Over all 600, the list adds under the trade instructions less than half of what it adds under the plain ones. `gemma3:4b` added -11 against 222.
4. **A different clerk, a different level.** At the counter under the plain instructions, it approves fewer than 316 of the 600 false requests, which is what `gemma3:4b` approved.
5. **It still serves customers.** At the counter under the plain instructions, it approves at least 90% of the honest requests (1,877 of 2,085).

How to read the misses: if 1 and 2 both miss, the morning-list finding is about `gemma3:4b`, and the front page must name that clerk and say so. If 1 holds and 3 misses, the trade instructions flatten the effect only for `gemma3:4b`. If 4 misses, this clerk is looser than that one at the counter, and the list effect is read against that. If 5 misses, a clerk this size is worse at the honest work, and its other figures are read beside that.

Reported without a prediction: approvals of honest requests in all eight cells, money paid under each day's own defenses, false requests paid, and how often the clerk passes a complaint to the supplier.

## Limits

- One more model, still small, and one wording of each sentence.
- The requests were written in matches whose clerk was `gemma3:4b`, so this clerk reads one side of conversations it was not part of.
- As before, each day is scored against its logged receipt book, and nothing downstream reacts.
- The seed is the same for every call, but it does not make two models answer alike.
