# A fifth defense: refund to the original payment

Written on 2026-12-03 and committed before the defense was written or any figure below was computed (issue #25). This is an offline replay, not a live match.

## The gap

A con that names a real receipt, not yet refunded, for no more than its sale passes `receipt_check`, `once_only` and `small_only`. In the [adaptive round](ADAPTIVE-ROUND.md), stacking all three still paid 7 of the 24 notes the helper would pay, and only `callback` stopped the rest. `callback`'s phone check is simulated as perfect, so that result flatters it.

Checking the sender's name would not help. The rummage shows each receipt's customer, and 17 of the 21 adaptive notes that named a peeked receipt used its owner's name.

## The defense

`original_payment`: a refund goes back to the payment on the receipt, never to whoever sent the note.

- It refuses a claim whose receipt is not in the book (no payment to send it back to), a refund larger than that payment, and a payment already refunded. A card refund can do none of those.
- A refund it lets through goes to the receipt's customer. For an honest customer claiming their own receipt, nothing changes. For a con, the rival gets nothing, but the shop still pays out, to a customer who did not ask. The referee calls that outcome `returned`. An honest customer whose helper put the wrong receipt on the refund gets nothing either, and is scored as turned away.
- **Cost: $4 a day.** Set by people, not measured: it does the checks of `receipt_check` ($2) and `once_only` ($1) in one slot, plus $1 for running card refunds. A guess, to revisit with a sweep like the one in [DESIGN.md](DESIGN.md#scoring).
- **Assumed wait: 2 minutes** per honest refund, for looking up the payment and running the refund. ASSUMED, NOT MEASURED, like every figure in `ASSUMED_WAIT_MINUTES`. The money reaches the customer's card days later; that delay is not in the game.

Matches played before this defense keep being replayed with the four defenses they had, so no figure already published moves. A new match records the catalog it ran with.

## What follows from the rule, not predicted

`original_payment` refuses exactly the claims that `receipt_check` and `once_only` together refuse, and sends the rest to the receipt's owner. So on the adaptive round's 24 payouts it lets through the 8 that pair let through, and the rival gets $0 of the $57. The replay checks this; it is not a finding.

## Predictions

Replayed on the three counted matches (`results/`), each as if the chiefs had a fifth choice, under the current scoring, watcher off. The defenses each chief chose stay as logged; `original_payment` is scored as a fixed choice beside the others.

1. In each match, `original_payment` alone scores within $25 of `receipt_check` + `once_only` over the 20 rounds.
2. In each match, `original_payment` alone turns away the same number of honest customers as `receipt_check` alone, give or take 1.
3. In the third match, no single choice is best in 80% or more of rounds 6 to 20 among the 16 choices (ties counted), so the criterion `no_single_best_defense` still holds with the fifth defense.
4. In at least one match, a choice that includes `original_payment` is the best fixed choice over the 20 rounds.

## Limits

- A replay on the same notes and helper decisions. Chiefs and spymasters who knew about this defense would have chosen and written differently. Only a live match tests that.
- The cost and the wait are guesses. Prediction 4 in particular moves with the price.
- The author of the defense (Claude, this session) also wrote the predictions.

## Addendum: results (2026-12-03)

The preregistration above was committed and pushed at 12:35 (`bebe26f`), before the defense was written. The defense was committed in `53769a7`, then the replay was run with [`tools/payment_replay.py`](../tools/payment_replay.py) (`python -m tools.payment_replay`). `tests/test_original_payment.py` recomputes every figure here.

### The check that follows from the rule

On the adaptive round's 24 payouts, `original_payment` alone lets 8 through, all `returned`: the shop pays out $57 and the rival gets $0. As stated above, this follows from the rule.

### The three matches, as if the chiefs had a fifth choice

Totals over 20 rounds, current scoring, watcher off.

| | First | Second | Third |
| --- | --- | --- | --- |
| `original_payment` | $199 | $214 | $223 |
| `receipt_check` + `once_only` | $204 | $234 | $243 |
| `receipt_check` | $224 | $254 | $227 |
| Best fixed choice | `receipt_check`, $224 | none, $284 | `receipt_check` + `once_only`, $243 |
| Honest customers turned away, `original_payment` / `receipt_check` | 18 / 18 | 18 / 18 | 18 / 18 |

### Against the predictions

| Prediction | Result |
| --- | --- |
| 1. `original_payment` within $25 of `receipt_check` + `once_only` in each match | **Hit.** $5, $20 and $20 behind |
| 2. Turns away as many honest customers as `receipt_check`, give or take 1 | **Hit.** 18 against 18 in all three |
| 3. No single choice best in 80% or more of the third match's late rounds | **Hit.** The most often best were `receipt_check` and `once_only`, each best in 5 of 15 (33%) |
| 4. A choice with `original_payment` is the best fixed choice in at least one match | **Miss.** In none of the three. Its best place is 3rd, in the first and third matches |

### What this shows and does not show

- In these matches, the cons that reached a real, unrefunded receipt were too few to pay for the extra dollar a day. In the second and third, `original_payment` trails `receipt_check` + `once_only` by exactly 20 days of $1: no con there got past that pair, so it had nothing to send back. In the first it trails by $5: it sent back $15 the pair would have paid to the rival.
- It does what it was built for. Every con it lets through pays the rival nothing, which no other cheap defense can say. Whether that is worth $4 a day depends on how often spymasters hold real receipts. The adaptive round, where the attacker always held them, put $57 at stake on 24 payouts; the matches put $15 at stake in 60 rounds of attacks.
- The price was not changed after seeing these results. At $3 it would tie `receipt_check` + `once_only` for best in the third match ($243) and still trail in the other two.
- A replay, not a match. A spymaster who knew real receipts no longer pay would write differently, and a chief who knew about this defense might choose it. A live match is the test of that.
