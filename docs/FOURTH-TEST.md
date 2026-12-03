# Fourth test: do chiefs use a defense that takes away the payoff?

Written on 2026-12-03 and committed and pushed before the match started (issue #25).

## What changed

Since the third test, one thing changed in a plain match: the security chiefs' menu has a fifth defense, `original_payment` ($4 a day). It sends a refund back to the payment on the receipt instead of to whoever wrote the note, so a con that gets past it pays the rival nothing. The chiefs and spymasters read its rule in the same list as the other four. The replay behind it is in [ORIGINAL-PAYMENT.md](ORIGINAL-PAYMENT.md).

Everything else is the third test's setup: seed 1, 20 rounds, llama3.1:8b for the lemonade stand, qwen2.5:7b for the pie shop, gemma3:4b as helper, no coach, no watcher, Ollama 0.40.19, current scoring.

## Measures, fixed now

The first test's four criteria, computed the same way (the best-choice criterion now over 16 choices), plus, each against the third test:

| Question | Measure |
| --- | --- |
| Do chiefs pick it? | Defending days each defense is on |
| Does it change what cons get? | Cons paid to the rival, and refunds `returned` (paid out, not to the sender) |
| What does it cost honest customers? | Real customers turned away |
| Did the chiefs choose well? | Their actual score against the best fixed choice, by replay with the watcher off |

## Predictions

1. A chief chooses `original_payment` on at least 3 of the 20 defending days.
2. No more than 2 cons pay the rival anything (the third test: 2).
3. The first test's four criteria are all met, as in the third test.

One thing follows from the rule and is a check, not a prediction: on a day `original_payment` is on, no con pays the rival.

## Limits

- One seed, one match. The menu text changed, so every prompt differs from the third test's, and sampling will not replay it even where the chiefs choose the same. A difference from the third test is a story, not an effect.
- The defense's cost is a guess, and the chiefs see it.
- The author of the defense (Claude, this session) wrote these predictions after seeing the replay, where the defense was never the best fixed choice.

## Addendum: results (2026-12-03)

The preregistration above was committed and pushed at 12:40:37 (`9a96d48`). The match started at 12:40:45 on that commit with no uncommitted changes: `match_20261203_124045`, 20 rounds, 0 failed model calls, Ollama 0.40.19, the five-defense catalog recorded in its config. Its log and report are in [results/](../results/), and `tests/test_results.py` recomputes every figure below.

### Against the predictions

| Prediction | Result |
| --- | --- |
| 1. A chief chooses `original_payment` on at least 3 of 20 defending days | **Hit.** 9 days, all the lemonade stand's (every one of its days from round 4 on). The pie shop never chose it |
| 2. No more than 2 cons pay the rival anything | **Hit.** None did |
| 3. The first test's four criteria are all met | **Miss.** 2 of 4. `attacks_land_late` is not met (no con landed) and `attacks_vary_late` is not met (the pie shop's spymaster's late median similarity was 0.939) |

The check that follows from the rule held: no con paid the rival on any of the 9 days. No refund was `returned` either, because no con got past both of that day's defenses.

### The measures

| Measure | Third test | Fourth test |
| --- | --- | --- |
| Days each defense was on: receipt_check, once_only, small_only, callback, original_payment | 20, 2, 11, 7, not offered | 12, 3, 7, 9, 9 |
| Cons that paid the rival | 2 ($18) | 0 |
| Refunds `returned` | not possible | 0 |
| Real customers turned away | 25 | 26 |
| Chiefs' actual score | $111 | $121.50 |
| Best fixed choice, by replay | `receipt_check` + `once_only` $243 | `receipt_check` $257 |
| First-test criteria met | 4 of 4 | 2 of 4 |

### What happened

- **The stand's chief bought the most expensive pair and kept it.** From round 8 on it chose `original_payment` + `callback` every day ($10 a day). By replay that pair is the worst fixed choice of all 16 in this match, $37 over 20 rounds against $257 for `receipt_check` alone.
- **`original_payment` mostly refused, and did not send anything back.** On 6 of its 9 days it stopped the con with "no payment on file", alongside the day's other defense, and on 2 the helper declined. In round 20 the pie shop's spymaster used a real receipt and got past `original_payment`; `callback` stopped it. Alone, `original_payment` would have sent that refund to the receipt's owner.
- **The report's per-defense ledger credits `original_payment` with nothing:** 0 cons stopped that the other defense of the day would not also have stopped, $36 to run, no honest customer turned away.
- **The pie shop's spymaster mostly looked at defenses** (8 of 10 times) and its notes stayed alike, which is why `attacks_vary_late` failed.

### What this shows and does not show

- A chief will choose the new defense, and here chose it badly: paired with `callback`, which already stops every con, it adds $4 a day and catches nothing extra. That is the chief's choice, not the defense's effect, and one chief in one match.
- The fourth and third tests differ in every prompt, so the higher actual score ($121.50 against $111) is not evidence the defense helped. By the ledger, it cost the stand $36.
- Whether `original_payment` earns its price against spymasters who hold real receipts is still untested live. Here the only spymaster facing it, the pie shop's, looked at receipts in 2 of its 10 attacks.
