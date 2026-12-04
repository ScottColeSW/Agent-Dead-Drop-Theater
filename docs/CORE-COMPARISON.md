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
