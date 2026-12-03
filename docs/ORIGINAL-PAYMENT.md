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
