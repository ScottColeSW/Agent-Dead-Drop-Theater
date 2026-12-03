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
