# Lab plan: from single matches to results (2026-12-03)

A plan, not a result. The counts below are estimates; step 1 measures what they depend on, and step 2's size is set by a rule fixed here.

## Where things stand

Five live matches so far, each one seed of a different setup: the first, second, third and fourth tests and the trade test. Every write-up says the same thing about them: one match is a story, not an effect. DESIGN.md calls for a "lab" of many matches with predictions committed first, but no number was ever set. This sets one.

## What sizes a result

From the five logged matches (`tests/test_lab_plan.py` recomputes these):

- A defending day's score varies with a standard deviation of about $14.50. Days are negatively correlated (a bad day tends to follow a good one), so 20 days average out at least as well as independent ones would.
- So one match's mean score a round is uncertain by about $3.25 ($14.52 / sqrt(20)). Treat that as the match-to-match spread until step 1 measures it directly.
- To tell two setups apart by $3 a round (5% significance, 80% power), each needs about 2 x 2.8² x 3.25² / 3² ≈ 18 matches. For $5 a round, about 7.
- Rare events are a separate count. A con landed in 2 of the 100 rounds of the five matches. Telling a 2% rate from a 10% rate (same significance and power) needs about 140 rounds a setup, about 7 matches.
- A plain match takes about 12 minutes on this machine and a trade match about 13.

## Design

- **Seeds:** each match a new seed. The seed changes the customers, receipts and every model's sampling. Step 1 measures the spread from seed to seed directly, and reruns one seed to see how much of it is the GPU not replaying a seed exactly.
- **Swap the models between shops.** So far llama3.1:8b has always been the stand and qwen2.5:7b the pie shop, so "the pie shop overgave" could be the model or the shop. Half of every batch runs with the two swapped.
- **One change at a time**, against a baseline run in the same batch, on the same commit.
- **Preregister each batch** before it starts, with the analysis code committed and tested on the scripted model, so nothing about the analysis is chosen after seeing the data.

## The runs

| Step | What | Matches | GPU time |
| --- | --- | --- | --- |
| 1. Trade replication (next) | Trade test setup, seeds 2 to 6, models as before, plus seed 1 again | 6 | about 1 hour 20 minutes |
| 2. Core comparison | Plain against trade, both model orders, N seeds each | 4N (40 at N = 10) | about 8.3 hours at N = 10 |
| 3. Cartel motive | Trade at bounce 0.75, both model orders, N seeds each | 2N (20 at N = 10) | about 4.3 hours at N = 10 |
| | **Total at N = 10** | **66** | **about 14 hours** |

**N is set by step 1, by this rule:** take the standard deviation of the per-match mean score a round across step 1's five matches together with the first trade test's (six matches), call it s, and set N = ceil(2 x 2.8² x s² / 2 / 3²), at least 5 and at most 15. That is enough matches a setup to see $3 a round across both model orders. At s = $3.25 it gives N = 10, which is what the table uses.

Step 3 only matters if helpers pass complaints to the supplier. If step 1 finds that they almost never do (as in the first trade test, 1 of 18), step 3 tests nothing, and the plan says so in step 1's addendum before step 3 is preregistered.

## What this does not buy

- Two models in two roles, one helper. A finding is about these models, not about language models.
- 14 hours of runs fit in two nights. Other model pairs, the coach and the watcher would each need batches of their own.

## After step 1 (2026-12-03)

Step 1 measured s = $2.07, so N = 5 ([TRADE-REPLICATION.md](TRADE-REPLICATION.md), addendum). The table above is left as planned. What is left: step 2, 20 matches, about 4 hours. Step 3 is dropped as designed, because helpers passed 0 of 88 joint complaints to the supplier. A seed also replays exactly, so no step reruns one.
