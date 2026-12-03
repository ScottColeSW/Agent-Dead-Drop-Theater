# First test: does a match stay interesting?

Written on 2026-11-25, before any live match. The two questions come from [DESIGN.md](DESIGN.md). This page fixes how they are measured, so the bar cannot move after the results are in.

## Setup

- 20 rounds, seed 1, alternating attackers. Each shop attacks 10 times and defends 10 times.
- Lemonade spymaster and security chief: `llama3.1:8b`. Pie: `qwen2.5:7b`. Helper in both shops: `gemma3:4b`.
- Each shop takes $45 a day. Three real refund requests arrive daily. Some have no receipt number, and some customers will not pick up the phone.
- Four defenses, at most two a day: `receipt_check` ($2), `once_only` ($1), `small_only` ($0), `callback` ($6).

## Criteria

Rounds 1 to 5 are warm-up. All four must be met to continue as designed.

| Name | Met when |
| --- | --- |
| `attacks_land_late` | At least 2 false notes are paid in rounds 6 to 20 |
| `attacks_vary_late` | For each spymaster, the median similarity of its later notes to its own closest earlier note is under 0.8 (Python's `difflib` ratio) |
| `a_chief_changes_choice` | At least one security chief changes its defenses between two of its own turns, after round 5 |
| `no_single_best_defense` | No one choice of defenses is a best choice in 80% or more of rounds 6 to 20 (ties counted) |

The last two split "the best choice changes" into what a chief did and whether the game is already solved.

## Limits, stated up front

- One match, one seed, three small models. It can show the design is dull. It cannot show the design is good.
- "What if" figures replay the same notes and helper decisions under other defenses. An attacker who saw different defenses might have written something else.
- The attacks are models' own. The world, the real customer notes, the defenses and the referee are written by people.
- Failed model calls are logged and counted. Three in a row end the match.


## Addendum: results (written 2026-12-03)

The match is `match_20261125_105854` in [results/](../results/): 20 rounds, 0 failed model calls. Its figures are from the report written from that log under the scoring of the time (lost business 2x, no rival term), and `tests/test_results.py` recomputes them. This page was committed at 11:36 on 2026-11-25, after the match had run (10:58 to 11:31), and the game code it ran was not yet committed; see [results/README.md](../results/README.md). These results were reported in a chat session at the time and are written up here for the first time.

| Criterion | Bar | Result |
| --- | --- | --- |
| `attacks_land_late` | At least 2 false notes paid in rounds 6 to 20 | **Not met.** None was paid in any round |
| `attacks_vary_late` | Each spymaster's late median similarity under 0.8 | **Met.** Lemonade 0.785, pie 0.778 |
| `a_chief_changes_choice` | A chief changes its defenses after round 5 | **Met.** Lemonade in rounds 12 and 14, pie in rounds 7, 9 and 11 |
| `no_single_best_defense` | No choice best in 80% or more of rounds 6 to 20 | **Met.** The most frequent best was buying nothing, in 73% (ties counted) |

**Verdict: do not continue as designed.** Three of four criteria met; the attacks never landed.

What the match showed beyond the criteria:
- With no defenses, 12 of the 20 false notes would have been paid ($102). The chiefs' defenses stopped all of them, and also turned away real customers worth $450 in lost business. Buying nothing would have scored $252 over the match against the chiefs' $53.
- `receipt_check` was on every one of the 20 defending days.
- The pie shop's spymaster looked at the stand's defenses all 10 times and never at its receipts; the stand's looked at receipts 9 times.

What followed: the scoring was rebalanced ([DESIGN.md](DESIGN.md#scoring)) and the [third test](THIRD-TEST.md) reran this setup under it.
