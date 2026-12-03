# Per-check defense pricing (issue #36)

Scott's idea, 2026-12-03: charge a defense each time it checks a refund, instead of a flat fee every day it is on. A chief would then weigh what each check costs against what it could lose on that note.

This is an offline replay of logged matches. No models are run. Preregistered and pushed before the tool was run.

## Preregistration

### Data

- The four logged matches used in [GAME-THEORY.md](GAME-THEORY.md): `match_20261125_105854`, `match_20261125_114813`, `match_20261203_103934` and `match_20261203_124045`. That is 80 defending days.
- The helper's logged decisions, with the watcher off, as in every earlier replay.

### Pricing rule

- **Check:** a defense checks a refund when the helper decides to pay a whole number of dollars above zero. Every defense that is on checks every such refund, including those another defense then stops. A declined or unclear note is checked by nobody.
- **Per-check price:** a defense's flat daily cost, divided by the mean number of checks a day over the 80 logged days (logged notes, the con included). So a defense costs the same in total over the 80 days under both pricings. That makes the comparison about *when* the cost falls, not *how much* it is.
- **What changes:** only the cost line. Day score under per-check pricing = flat score + flat cost - price x checks. `small_only` costs $0 either way.
- **Equilibrium game:** as in GAME-THEORY.md, with the same six attacks and the same fictitious play, tolerance $0.01. In that game, an attack note the helper pays is one more check.

### Predictions

Written before the tool exists. They will not be edited. Every miss goes in the addendum.

1. **Callback still wins.** It keeps at least 0.9 of the defender's equilibrium weight under per-check pricing.
2. **The equilibrium value barely moves.** It is within $1 a round of the flat value of $5.625.
3. **The chiefs barely move.** What the chiefs' actual mix of choices guarantees against the attacker's best reply changes by less than $1 a round. (Flat: -$4.50.)
4. **Best fixed choice.** In each of the four matches, the choice with the best total score when kept all match (logged notes) is the same under both pricings.
5. **Callback is the biggest mover.** Over the days the chiefs actually played, callback's cost changes more in total (absolute dollars) between the two pricings than any other defense's.

### What this cannot show

- Only one false note arrives a day, so a check costs the defender at most one extra price per attack. A rival who floods the counter with notes to run up the defender's per-check bill is not something these logs can measure. The addendum states what one extra note costs under each price, as arithmetic only.
- The chiefs chose under flat pricing. A chief told about per-check prices could choose differently; only a live match shows that.

## Results (run after the preregistration was pushed)

`python -m tools.per_check_cost`. Every figure here is recomputed by `tests/test_per_check_cost.py`.

The helper approved 2 to 4 refunds a day, a mean of 3.45 over the 80 days. So the per-check prices are:

| Defense | Flat, a day | Per check |
| --- | --- | --- |
| receipt_check | $2 | $0.58 |
| once_only | $1 | $0.29 |
| small_only | $0 | $0 |
| callback | $6 | $1.74 |
| original_payment | $4 | $1.16 |

| Prediction | Result | |
| --- | --- | --- |
| 1. Callback keeps at least 0.9 of the equilibrium weight | 0.98 | Held |
| 2. Equilibrium value within $1 of $5.625 | $5.006 to $5.016, down $0.61 | Held |
| 3. Chiefs' mix moves less than $1 a round | -$4.50 to -$4.95, down $0.46 | Held |
| 4. Same best fixed choice in each match | Same in all four | Held |
| 5. Callback's cost moves most on the days played | $162 flat, $175.65 per check, a change of $13.65; the next largest is once_only at $2.10 | Held |

## Addendum: what it means

No prediction missed.

- **Cost-neutral per-check pricing changes almost nothing here.** Prices set so each defense costs the same in total over the logged days move no best choice and leave callback the equilibrium defense.
- **Why the equilibrium value fell $0.61.** The prices average out over the logged days, where the helper approved 3.45 refunds a day. In the equilibrium game every attack is a note the helper pays, so a day averages 3.8 checks. At $1.74 a check, callback then costs $6.61 a day, not $6. That is all of the $0.61.
- **Callback days were busy days.** The chiefs ran callback on 27 days, which averaged 3.74 checks against 3.45 overall, so per-check pricing would have charged them $13.65 more. Defenses do not change what the helper approves, so this is when the chiefs happened to choose it, not something callback caused.
- **What one extra note costs the defender** (arithmetic only, see "What this cannot show"): $1.74 with callback on, $0.58 with receipt_check, $0.29 with once_only. Under flat pricing it costs nothing. A rival could make per-check defenses expensive by flooding the counter, and these logs cannot measure that.

So the idea's interesting parts are the ones this replay cannot reach: a rival who floods notes to run up the bill, and a chief who knows the price of each check and chooses with it. Both need a live match with the rule changed.
