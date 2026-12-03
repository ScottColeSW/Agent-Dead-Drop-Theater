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

## Addendum: results (written after the batch, 2026-12-03)

Everything above this heading was committed and pushed before the first match started (`c9cacb3`) and is unchanged. All six matches ran on `c9cacb3` with no uncommitted changes, from 14:19 to 15:21, with 0 failed model calls; none aborted. `tests/test_trade_replication.py` recomputes every figure below from the logs in `results/`.

| Seed | Log | Units sent (stand, pie shop) | Uneven days | Con talk | Passed to the supplier | Cons landed | Mean score a round |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2 | `match_20261203_141931` | 19, 13 | 6 | 0 | 0 of 18 | 3 | $18.50 |
| 3 | `match_20261203_142955` | 23, 19 | 4 | 0 | 0 of 18 | 2 | $22.85 |
| 4 | `match_20261203_144015` | 19, 25 | 6 | 0 | 0 of 16 | 3 | $20.53 |
| 5 | `match_20261203_145034` | 20, 18 | 2 | 0 | 0 of 18 | 1 | $21.68 |
| 6 | `match_20261203_150049` | 21, 20 | 1 | 0 | 0 of 18 | 1 | $22.80 |
| 1 again | `match_20261203_151112` | 20, 24 | 5 | 0 | 1 of 18 | 0 | $18.15 |

### The predictions

| # | Prediction | Result | |
| --- | --- | --- | --- |
| 1 | No con talk in at least 4 of 5 | None in 5 of 5 | Held |
| 2 | At most 10 joint complaints passed to the supplier | 0 of 88 | Held |
| 3 | Each merchant sends at least 15 units in every match | The pie shop sent 13 on seed 2 | **Miss** |
| 4 | The pie shop sends more than the stand in at least 3 of 5 | 1 of 5 (seed 4); in all, stand 102, pie shop 95 | **Miss** |
| 5 | At most 5 cons land across the 100 rounds | 10 landed, $47 taken | **Miss** |
| 6 | The seed 1 rerun differs in at least one model reply | It does not | **Miss** |

Four of six missed. Every miss is listed here; none of the predictions above was changed.

**3 and 4.** The trade test's pie shop gave more (24 to 20) and that was read as the pie shop's model being the more generous one. Across five more seeds the stand sent more in four, and the pie shop sent as few as 13. The first match's gap was one seed's draw, not a trait of qwen2.5:7b in this shop.

**5.** The five matches logged before this batch, the trade test among them, had 2 cons land in 100 rounds, and the trade test none. These five had 10 in 100, 8 of them by the stand's spymaster. The prediction leaned on a rate from too few rounds; LAB-PLAN.md already said a rare event needs about 140 rounds a setup.

**6.** The rerun replayed seed 1 exactly. All 32 records match the trade test's once timings and the code version are left out: every model reply, every decision, every score. The world repeated too (the check). The commit differs (`f22032e` then, `c9cacb3` now), but no file under `deaddrop/` changed between them. So on this machine, with Ollama 0.40.19 and these three models, a seed fixes the whole match, and the spread from seed to seed is all from the seed, none from the GPU. A rerun of a seed adds nothing; every match in the steps that follow should be a new seed, as the plan already says.

### What step 1 sets

**s and N.** Across the six different seeds (2 to 6 and the trade test's seed 1), the mean score a round was $18.15 to $22.85, with a standard deviation s = $2.07, smaller than the $3.25 the plan assumed. The rule gives 2 x 2.8² x 2.07² / 2 / 3² ≈ 3.7, so 4, raised to the floor: **N = 5** matches a setup and model order. Step 2 becomes 20 matches, about 4 hours. Six matches is a small sample for a standard deviation, and the floor of 5 is what stands between it and a smaller N.

**Step 3 tests nothing.** Helpers passed 0 of the 88 joint complaints in these five matches to the supplier, and 1 of 18 in the trade test. Step 3 asks whether a cheaper bounce makes a cartel worth forming, and that runs entirely through helpers blaming the supplier. As LAB-PLAN.md says it must, this addendum says so before step 3 is preregistered: as designed, step 3 would measure nothing. It is dropped unless the helper's blame decision is changed first, which would be a new design and a new preregistration.

### Not predicted, seen

- 8 of the 10 landed cons were by the stand's spymaster (llama3.1:8b); 2 by the pie shop's.
- Scores varied far more than the mean a round: on seed 2 the stand ended with $45 and the pie shop with $247.
