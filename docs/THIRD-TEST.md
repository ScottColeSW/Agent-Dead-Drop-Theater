# Third test: does the new scoring change what security chiefs choose?

Written on 2026-12-03, before the match started.

## What changed

Since the first test, the scoring changed and nothing else in a plain match did. Lost business is 1.5 times each turned-away customer's sale, down from 2, and a security chief's day score subtracts the money the rival conned out of its shop a second time, since the rival gains it. The reasons and the offline replay behind them are in [DESIGN.md](DESIGN.md#scoring).

The match uses the first test's setup: seed 1, 20 rounds, llama3.1:8b for the lemonade stand, qwen2.5:7b for the pie shop, gemma3:4b as helper, no coach, no watcher. The coach prompt fix also changed code, but coaches are off here.

## Measures, fixed now

The first test's four criteria, computed the same way, plus:

| Question | Measure |
| --- | --- |
| Do chiefs choose differently? | Share of defending days with no defense, and how often each defense is on, against the first test |
| Is buying nothing still the obvious answer? | Share of late rounds where "none" is among the best choices by replay, against the first test's 82% |
| Did the chiefs choose well? | The chiefs' actual score against the best fixed choice, by replay under the new scoring |

## Predictions

1. "None" is among the best choices in fewer than 60% of late rounds.
2. The chiefs still keep `receipt_check` on most days, as in the first test, so the change shows up more in the replay than in their choices.
3. No con lands more than twice. The helper declined nearly every false note in both earlier matches, and the helper prompt did not change.

## Limits

One seed, one match. The models may behave differently from the earlier match for reasons unrelated to scoring, since sampling with the same seed does not replay identically once any prompt text differs.
