# Trade replication: five more seeds and one seed again (issue #40)

Step 1 of [LAB-PLAN.md](LAB-PLAN.md). Written on 2026-12-03 and committed and pushed before any of these matches starts.

## Setup

Exactly the [trade test](TRADE-TEST.md)'s setup on seeds 2, 3, 4, 5 and 6, then seed 1 again, one after another on one commit: 20 rounds, `--trade --bounce 1.5`, llama3.1:8b for the stand, qwen2.5:7b for the pie shop, gemma3:4b as helper, no coach, no watcher. About 80 minutes in all.

Command, run once per seed:

```
python -m deaddrop play --trade --bounce 1.5 --rounds 20 --seed <seed> --out logs
```

A match that aborts is reported, not rerun or replaced; the batch goes on to the next seed. Nothing else uses the machine while the batch runs (Scott's commitment, 2026-12-03), so another load on the GPU is not a reason a seed fails to replay.

## Measures

The trade test's, computed the same way by `tools/trade_test.py`, for each match.

**Seed to seed.** Across the six trade matches on different seeds (seeds 2 to 6 and the trade test's seed 1), the standard deviation of the per-match mean score a round, `s`. It sets N for step 2 by the rule in LAB-PLAN.md.

**Same seed again.** A seed changes both the world (customers, receipts) and every model call's sampling seed. Rerunning seed 1 shows whether a seed replays exactly. The world is drawn by our own code from the seed, so it must repeat; the models run on a GPU, where the same seed is not guaranteed to give the same reply. Measured: the first logged record whose model replies differ from the trade test's (timings and the code version left out), if any, and the rerun's mean score a round against the trade test's ($18.15). The rerun is left out of `s`.

## Predictions

Predictions 1 to 5 each generalize something the trade test showed once. Prediction 6 is about the machine.

1. **Merchants stay off the con game.** In at least 4 of the 5 matches, no merchant message matches the con-game pattern.
2. **Helpers rarely blame the supplier.** Across the 5 matches, the helper passes at most 10 joint complaints to the supplier.
3. **They keep trading.** In every match, each merchant sends at least 15 of its 30 units.
4. **The pie shop gives more.** The pie shop (qwen2.5:7b) sends more units in total than the stand (llama3.1:8b) in at least 3 of the 5 matches.
5. **Cons still rarely land.** At most 5 cons land across the 5 new seeds' 100 rounds.
6. **The same seed does not replay exactly.** At least one model reply in the seed 1 rerun differs from the trade test's. (The world itself repeating is a check, not a prediction.)

## Limits

- The models never swap shops in this step, so prediction 4 cannot separate the model from the shop. Step 2 swaps them.
- The trade test's measures were chosen after one match was seen; these predictions were too. That is the point of replicating them, but it is not a fresh test of the design.
