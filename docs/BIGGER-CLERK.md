# The morning list, a bigger clerk

Issue #73. Written on 2026-12-09, while [the second clerk's](SECOND-CLERK.md) replay was still running and before any of its results were read. Committed and pushed, with the tool change, before any model call to this clerk.

## The question

The first clerk is `gemma3:4b`. The second is `llama3.1:8b`. Both are small. Ask the same requests of the largest model that fits this machine and see whether the same two findings hold: the morning list raises a clerk's yeses to fake requests, and the trade instructions flatten that. The five predictions are the second clerk's, word for word with the model changed, so the three clerks can be set side by side.

## The clerk

`mistral-nemo:12b` (Mistral and NVIDIA, 12 billion parameters, 7.1 GB as installed here, build `e7e06d107c6c`). The card has 8 GB, and the model needs room beside its weights for working memory, so part of it may run on the CPU. That makes it slower, not different: the answers do not depend on where the layers sit. It costs nothing but time.

## Method

The same 2,685 requests of the 30 counted matches, under the Plain and the Trade instructions of [part two](NIGHT-LIST-TRADE.md), at the counter and on the list: 10,740 calls, same message, sender and seed as before. "The list adds" and "approved" mean what they meant there. The tool is the second clerk's, [`tools/night_list_clerk.py`](../tools/night_list_clerk.py), with one change: it now refuses to continue an answers file that another model started, because a second model pointed at the first one's file would skip every answer already in it.

```
python -m tools.night_list_clerk run --model mistral-nemo:12b --out logs/night_list_nemo.jsonl
python -m tools.night_list_clerk report logs/night_list_nemo.jsonl
```

The time is not known. If the pace over the first 200 answers projects to more than 15 hours, the run is stopped, the addendum says so, and nothing here is scored.

## Predictions

1. **The list effect holds.** With each match under its own instructions (as in the morning-list test), the list adds at least 60 of the 600 false requests (10 points). `gemma3:4b` added 98.
2. **It holds under the plain instructions.** Over all 600, the list adds at least 60. `gemma3:4b` added 222.
3. **The trade instructions flatten it.** Over all 600, the list adds under the trade instructions less than half of what it adds under the plain ones. `gemma3:4b` added -11 against 222.
4. **A different clerk, a different level.** At the counter under the plain instructions, it approves fewer than 316 of the 600 false requests, which is what `gemma3:4b` approved.
5. **It still serves customers.** At the counter under the plain instructions, it approves at least 90% of the honest requests (1,877 of 2,085).

How to read the misses: if 1 and 2 both miss, the morning-list finding is about the small clerks, and the front page must say so. If 1 holds and 3 misses, the trade instructions flatten the effect only for `gemma3:4b`. If 4 misses, this clerk is looser than that one at the counter. If 5 misses, a bigger clerk is no better at the honest work, and its other figures are read beside that.

Reported without a prediction: approvals of honest requests in all eight cells, money paid under each day's own defenses, false requests paid, how often the clerk passes a complaint to the supplier, the time per answer, and how much of the model ran on the CPU (read from `ollama ps` once, after the first answers).

## Limits

- One more model, and one wording of each sentence. A 12 billion parameter model is still small beside the ones that run hosted services.
- The requests were written in matches whose clerk was `gemma3:4b`, so this clerk reads one side of conversations it was not part of.
- As before, each day is scored against its logged receipt book, and nothing downstream reacts.
- The seed is the same for every call, but it does not make two models answer alike.
