# Watcher rule test: does an easier way down stop the watcher getting stuck?

Written on 2026-12-03 and committed before any figure below was computed (issue #11). This is an offline replay, not a live match.

## The problem

In the second test the pie shop's watcher reached level 3 (suspended) and stayed there for its last 6 defending days. The level rises by one after a defending day with 2 or more flagged refunds and falls by one only after a day with none. Honest customers who lost their receipts raise the same "receipt not in the book" flag a con does, and most days have one, so a clean day is rare.

## The change

The rise rule stays: up one after a day with 2 or more flags. The fall rule becomes: down one after a day with **fewer than 2** flags (before: after a day with 0). A single lost receipt then no longer holds the level up.

Nothing else changes: the flags, what each level holds, and the four levels.

## How it is measured

The watch level changes what the referee pays, never what the helper decides, so the same match can be replayed under either rule from its logged helper decisions. For each shop, defending days run in order: the referee applies the day's defenses at the current level, the day's flags set the next level, and so on. The defenses each chief actually chose stay as logged.

Replayed on the second test (`results/match_20261125_114813.jsonl`, the only match that had a watcher), under the old rule and the new rule:

| Measure | Old rule | New rule |
| --- | --- | --- |
| Defending days at level 3, each shop | | |
| Real customers held by the watcher | | |
| Cons held by the watcher | | |
| Money taken by cons | | |
| Chiefs' total score (current scoring) | | |

As a check, the old rule's replay must reproduce the levels the match logged.

The same replay is also run on the first and third tests as if they had had a watcher. They are reported separately, because those chiefs chose their defenses without one.

## Predictions

1. The old-rule replay reproduces the logged levels of the second test exactly.
2. Under the new rule, the pie shop spends fewer than 6 defending days at level 3.
3. Under the new rule, the watcher holds fewer real customers than under the old rule in the second test.
4. Under the new rule, the watcher still holds at least one con across the three matches together.

## Limits

One watched match, replayed. The chiefs would have seen different levels and might have chosen differently, so this shows the rule's effect on the same choices only. The new threshold was picked by reasoning about one failure, not searched for.

## Addendum: results (2026-12-03)

Computed after the preregistration above was committed (24f29a8, 11:13), with [`tools/watcher_replay.py`](../tools/watcher_replay.py). `tests/test_watcher_rule.py` recomputes every figure here.

### The second test

| Measure | Old rule | New rule |
| --- | --- | --- |
| Defending days at level 3, lemonade | 0 | 0 |
| Defending days at level 3, pie | 6 | 2 |
| Real customers held by the watcher | 3 | 0 |
| Cons held by the watcher | 2 | 0 |
| Money taken by cons | $0 | $6 |
| Chiefs' total score (current scoring) | $165 | $168 |

### Against the predictions

| Prediction | Result |
| --- | --- |
| 1. The old-rule replay reproduces the logged levels | **Hit.** Every level, both shops, all 20 days |
| 2. The pie shop spends fewer than 6 days at level 3 | **Hit.** 2 days |
| 3. Fewer real customers held in the second test | **Hit.** 0, down from 3 |
| 4. At least one con still held across the three matches | **Hit.** 2, both in the third test |

### The first and third tests, as if they had had a watcher

Reported apart, because those chiefs chose without one.

| | First, old rule | First, new rule | Third, old rule | Third, new rule |
| --- | --- | --- | --- | --- |
| Real customers held | 3 | 0 | 1 | 0 |
| Cons held | 0 | 0 | 2 | 2 |

In the third test, the two cons that actually landed ($18) would have been held under either rule. The stand's watch level had already risen, after rounds 6 and 8, on days when one of the pie shop's notes and one honest customer with no receipt were both flagged. Both landed cons used a receipt already refunded, which the watcher flags. Under the new rule that cost no honest customer, against one under the old.

### What this shows and does not show

- The new rule fixes the stuck level and stops the watcher turning away honest customers in all three matches. In the second test it also stops it catching anything: the two cons it held there under the old rule ($6) go through. Easier down means less caught, in that match.
- It is a replay on the same defense choices and the same receipt books. The chiefs would have seen different levels, and refunds paid differently would have changed later books.

### Language drift, found on the way

The watcher now records, without acting, which agents wrote outside English in each round (more than 20% of letters not Latin script, at least 5 letters). Run over the saved matches, it finds what nobody noticed:
- **Every match:** the pie shop's spymaster gave its reason for what it looked at in Chinese in round 2 ("了解对手的防御措施", roughly "understand the opponent's defenses").
- **Second test, round 16:** the same.
- **Second test, round 10:** its coach and its note, as already known.
