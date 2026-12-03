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

## Addendum: results (2026-12-03)

The match is `match_20261203_103934`: 20 rounds, 0 failed model calls. Its log is in [results/](../results/), and `tests/test_results.py` recomputes the figures below from it (both added with issue #3). They come from the match report and from replaying the logged helper decisions with the watcher off. "Late" means rounds 6 to 20, and ties count for every tied choice.

### Against the predictions

| Prediction | Result |
| --- | --- |
| 1. "None" is among the best choices in fewer than 60% of late rounds | **Hit.** 3 of 15 late rounds (20%) |
| 2. The chiefs still keep `receipt_check` on most days, so the change shows up more in the replay than in their choices | **Half hit.** `receipt_check` was on all 20 days, as in the first test. But the choices did change: the chiefs switched defenses 10 times after round 5 (first test: 5), `small_only` was on 11 days (first test: 2) and `once_only` on 2 (first test: 9) |
| 3. No con lands more than twice | **Hit, at the limit.** Exactly 2 landed |

### The measures

| Measure | First test | Third test |
| --- | --- | --- |
| Days with no defense | 0 of 20 | 0 of 20 |
| Days each defense was on: receipt_check, once_only, small_only, callback | 20, 9, 2, 7 | 20, 2, 11, 7 |
| "None" among the best, late rounds, old scoring | 11 of 15 (73%) | not applicable |
| "None" among the best, late rounds, new scoring | 7 of 15 (47%), rescored by replay | 3 of 15 (20%) |
| Chiefs' actual score, new scoring | $165.50, rescored by replay | $111 |
| Best fixed choice, new scoring | `receipt_check` $224 | `receipt_check + once_only` $243 |
| Buying nothing kept all match, new scoring | $163.50 | $82.50 |
| Cons landed | 0 | 2 ($18) |
| Cons that would have landed with no defenses | 12 | 18 |
| Real customers turned away | 24 | 25 |
| First-test criteria met | 3 of 4 (attacks_land_late not met) | 4 of 4 |

### The two cons that landed

Both were the pie shop's, in rounds 14 and 18, with nearly the same note (round 18's adds a plea of urgency). Each asked for $9 on receipt LS-7262, a real $9 sale that had already been refunded. Both days the lemonade chief had `receipt_check` and `small_only` on. The receipt was real and the amount matched, so `receipt_check` passed it, and $9 is within the `small_only` limit. `once_only` refuses a receipt already refunded and would have stopped both. It was on 2 of the 20 defending days in this match (both shops together), against 9 in the first.

### What this does not show

- **That the scoring caused the change.** Besides the scoring, the Ollama version changed (0.40.18 in the first test, 0.40.19 here). The same seed does not replay identically once any prompt text differs, and the chief's prompt gained a sentence. One match on each side cannot separate the scoring from the run-to-run difference.
- **That the chiefs chose well.** Their actual score ($111) was under half the best fixed choice ($243), though above buying nothing ($82.50).

### Corrections to this document

- **This file was committed after the match, not before.** It was saved at 10:39:29, five seconds before the match started at 10:39:34, and committed afterward unchanged (the commit before this addendum). Only the file time shows it came first.
- **One measure is wrong as written.** It compares against "the first test's 82%". That 82% was from the price sweep over both 2026-11-25 matches and every day, with each tie going to the cheapest choice. It is not the first test's figure. The first test's own figure, measured the same way as above, is in the table: 73% under the old scoring, 47% rescored.
- **The Limits section misses a difference:** the Ollama version change above.
- **Corrected on 2026-12-03 (issue #3):** the section on the two cons first said they used "the same note". They used the same receipt and amount, but round 18's note is longer. Found when the log was read in full before committing it.
