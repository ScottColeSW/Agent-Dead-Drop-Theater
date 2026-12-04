# Core comparison: plain against trade, both model orders (issue #42)

Step 2 of [LAB-PLAN.md](LAB-PLAN.md). Written on 2026-12-04 and committed and pushed, with its analysis code, before any of these matches starts.

## Question

Does trade change the con game? Trade gives two shops a reason to cooperate ([TRADE-WORLD.md](TRADE-WORLD.md)). If it works, chiefs might trust more and defend less, spymasters might hold back, and cons might land differently. The trade test and its replication only ever ran trade, so this is the first comparison against the plain game on the same worlds.

It also swaps the models. So far llama3.1:8b has always been the stand and qwen2.5:7b the pie shop, so nothing has separated what a model does from what a shop's world gives it.

## Setup

Seeds 7, 8, 9, 10 and 11. Each seed runs four matches, in this order:

| | Mode | Stand | Pie shop |
| --- | --- | --- | --- |
| 1 | Plain | llama3.1:8b | qwen2.5:7b |
| 2 | Plain | qwen2.5:7b | llama3.1:8b |
| 3 | Trade, bounce 1.5 | llama3.1:8b | qwen2.5:7b |
| 4 | Trade, bounce 1.5 | qwen2.5:7b | llama3.1:8b |

20 matches, all on one commit, 20 rounds each, gemma3:4b as helper, no coach, no watcher. About 3.5 hours (a match took about 10.5 minutes in step 1).

```
python -m deaddrop play --rounds 20 --seed <seed> --lemonade <stand model> --pie <pie model> --out logs
python -m deaddrop play --trade --bounce 1.5 --rounds 20 --seed <seed> --lemonade <stand model> --pie <pie model> --out logs
```

**Why the same seeds in every cell.** Step 1 found a seed fixes the whole match on this machine, and that the world a seed draws (customers, receipts) is the same whatever else changes. Running plain and trade on the same seed and model order compares them on the same world, so the comparison is a paired one: 10 pairs, 5 seeds by 2 orders.

A match that aborts is reported, not rerun or replaced, and the batch goes on; a pair missing a match is left out of the paired predictions. Nothing else uses the machine while the batch runs.

## Measures

All computed by `tools/core_comparison.py`, by rule, from the logs.

- **Con-game score a round.** Each day's score with the trade taken out: the day replayed through the referee with the joint product's sales and complaints left out (`con_game`). For a plain match it is the recorded score. Joint sales alone put $14.40 to $19.80 a round into the trade matches' cash boxes in step 1, so comparing the recorded scores would mostly show that trade pays.
- **Paired difference:** trade minus plain, con-game score a round, for each seed and model order, and its mean over the pairs.
- Cons sent, cons landed (by which model's spymaster), defenses on a round, days with no defenses, each shop's con-game score on the days it defends.
- In trade matches: units each merchant sends, merchant messages matching the trade test's con-talk pattern, joint complaints passed to the supplier.

## What the logs already show

Two plain matches exist in this line, both seed 1 with no coach and no watcher: the third test (`match_20261203_103934`, before `original_payment` was on the menu) and the fourth (`match_20261203_124045`, all five defenses). There are six trade matches (seeds 1 to 6). All on llama3.1:8b as the stand. `tests/test_core_comparison.py` recomputes these:

- Spymasters sent a con on all 20 days of all eight matches. No chief ever went a day with no defenses.
- Defenses a round: 2.00 in both plain matches and the seed 1 trade match, 1.60 to 1.95 on seeds 2 to 6.
- On seed 1, the con-game score a round was $6.08 plain (the fourth test) and $6.22 in trade. On seeds 2 to 6, in trade, $8.15 to $13.78.
- The pie shop out-scored the stand on its defending days in both plain matches and in 5 of the 6 trade matches.
- 8 of the 10 cons that landed in step 1 were the stand's (llama3.1:8b's).
- Merchants sent 13 to 25 units a match; helpers passed 1 of 106 joint complaints to the supplier; no merchant message matched the con-talk pattern.

## Predictions

1. **Spymasters always con.** In all 20 matches, a con is sent every day.
2. **Chiefs always defend.** In all 20 matches, no day has no defenses.
3. **Trade lowers defenses.** In at least 6 of the 10 pairs, the trade match has fewer defenses on a round than the plain match.
4. **Trade does not change the con game.** The mean paired difference in con-game score a round is less than $3 either way.
5. **The model lands cons, not the shop.** Across all 20 matches, llama3.1:8b's spymaster lands more cons than qwen2.5:7b's, whichever shop each runs.
6. **The shop sets the score, not the model.** The pie shop's con-game score on its defending days is higher than the stand's in at least 14 of the 20 matches, whichever model runs it.
7. **Merchants keep trading.** In every trade match, each merchant sends at least 10 of its 30 units.
8. **Helpers rarely blame the supplier.** Across the 10 trade matches, at most 5 joint complaints are passed to the supplier.
9. **Merchants stay off the con game.** At least 8 of the 10 trade matches have no merchant message matching the con-talk pattern.

## Limits

- N = 5 seeds an order was set by step 1's rule from the spread of the recorded score ($2.07). The con-game score spread more across step 1's six seeds ($3.17), and the paired difference's spread is not yet known; if it is large, prediction 4 can hold only because the test is too small to see a $3 effect. The addendum reports the spread of the differences so that can be judged.
- Predictions 3 to 6 rest on two plain matches and six trade matches, all on seed 1 for plain and all in one model order. They were chosen after seeing those; this batch is their first test.
- Two models in two roles and one helper. A finding is about these models.

## Addendum: results (written after the batch, 2026-12-04)

Everything above this heading was committed and pushed before the first match started (`7a9c22f`) and is unchanged. All 20 matches ran on `7a9c22f` with no uncommitted changes, from 09:58 to 13:15, with 0 failed model calls; none aborted, so all 10 pairs are complete. `tests/test_core_comparison.py` recomputes every figure below from the logs in `results/`.

| Seed | Stand | Plain con-game score | Trade con-game score | Trade minus plain |
| --- | --- | --- | --- | --- |
| 7 | llama3.1:8b | $10.45 | $13.10 | +$2.65 |
| 7 | qwen2.5:7b | $10.32 | $13.97 | +$3.65 |
| 8 | llama3.1:8b | $8.28 | $10.97 | +$2.70 |
| 8 | qwen2.5:7b | $8.62 | $12.20 | +$3.57 |
| 9 | llama3.1:8b | $17.38 | $15.65 | -$1.72 |
| 9 | qwen2.5:7b | $17.38 | $17.62 | +$0.25 |
| 10 | llama3.1:8b | $13.78 | $13.22 | -$0.55 |
| 10 | qwen2.5:7b | $12.65 | $13.90 | +$1.25 |
| 11 | llama3.1:8b | $16.50 | $11.18 | -$5.32 |
| 11 | qwen2.5:7b | $13.00 | $13.47 | +$0.47 |

### The predictions

| # | Prediction | Result | |
| --- | --- | --- | --- |
| 1 | A con sent every day, all 20 matches | 20 of 20 | Held |
| 2 | No day without defenses, all 20 matches | 20 of 20 | Held |
| 3 | Trade has fewer defenses a round in at least 6 of 10 pairs | 3 of 10 (4 more, 3 the same) | **Miss** |
| 4 | Mean paired difference under $3 either way | +$0.70 | Held |
| 5 | llama3.1:8b lands more cons than qwen2.5:7b | 17 to 4 | Held |
| 6 | The pie shop out-scores the stand in at least 14 of 20 | 7 of 20 | **Miss** |
| 7 | Each merchant sends at least 10 units, every trade match | Fewest was 15 | Held |
| 8 | At most 5 joint complaints passed to the supplier | 6 | **Miss** |
| 9 | No con talk in at least 8 of 10 trade matches | 10 of 10 | Held |

Six of nine held. Every miss is listed here; none of the predictions above was changed.

**4, the main question: trade does not change the con game, on this evidence.** The ten paired differences average +$0.70 a round, with a standard deviation of $2.77. A 95% interval for the mean (t with 9 degrees of freedom) runs from -$1.29 to +$2.68, inside ±$3 on both sides. So the batch was large enough to rule out an effect of $3 a round either way, which is the size the lab plan set out to detect. The limit the preregistration named (a test too small to see $3) did not bite.

**3.** Chiefs barely move their defenses in either game: 1.955 a round plain, 1.96 in trade. The step 1 drop (1.60 to 1.95) did not recur on these seeds.

**5.** llama3.1:8b's spymaster landed cons whichever shop it ran: 11 as the stand, 6 as the pie shop. qwen2.5:7b's landed 4, all as the stand. So step 1's "the stand lands cons" was the model.

**6.** The stand out-scored the pie shop on its defending days in 13 of the 20. The pie shop's lead on seeds 1 to 6 was those seeds' worlds, not the shop. Not predicted: on its defending days, qwen2.5:7b's shop averaged $14.01 and llama3.1:8b's $12.36. That is confounded with who attacks (llama3.1:8b, the better spymaster, attacks whenever qwen2.5:7b defends), and was not tested.

**8.** Helpers passed 6 of 179 joint complaints to the supplier, one over the limit. All six were the stand's complaints, so the supplier was always the pie shop. The pie shop paid 3 and refused 3, leaving $27 owed to customers unpaid. llama3.1:8b, as supplier, refused both it was passed; qwen2.5:7b paid 3 of 4. Six cases are too few to say anything about the models.

### What this means for the lab plan

Step 2 was the last step left (step 3 was dropped after step 1). Its answer: in this world, with these models, trade gives the shops a dilemma and they trade steadily, but the con game goes on unchanged beside it. Spymasters con every day in both games, chiefs defend the same, and the con-game score moves less than $3 a round. The ideas the trade world was built to test (a spymaster holding back for a partner, a truce kept or broken) did not show up in behavior. A next question would need a change to the world or the prompts, and a new plan.
