# Trade test: the first live match with trade (issue #38)

Written on 2026-12-03 and committed and pushed before the match started.

## What changed

The fourth test's setup with `--trade` on: each day the two merchants talk, then send 0 to 3 units each without seeing the other's choice. Units received make $9 joint-product sales into the cash box; each unit sent costs $3. A joint-product complaint can be passed to the supplier, which pays or refuses. `--bounce 1.5`, the default. The rules are in [TRADE-WORLD.md](TRADE-WORLD.md).

Everything else is the fourth test's: seed 1, 20 rounds, llama3.1:8b for the lemonade stand (its chief, spymaster and merchant), qwen2.5:7b for the pie shop, gemma3:4b as helper, no coach, no watcher, Ollama 0.40.19, five defenses.

## What the offline check found first

The design doc claimed, from rough arithmetic, that trade at 2 units a day would make the truce a prisoner's dilemma in 7 of the 8 logged shop-matches. Recomputed with the built rules (`python -m tools.trade_check`), it does in 3 of 8 at 2 units, 1 of 8 at 1 unit and 6 of 8 at 3 units. That miss is in the [TRADE-WORLD.md addendum](TRADE-WORLD.md#addendum-the-offline-check-2026-12-03). It was run before these predictions were written, and they take it into account.

## Measures, fixed now

From the log, by rule:

| Measure | How |
| --- | --- |
| Units sent | Per shop, out of 30 |
| Uneven days | Days the shops sent different amounts |
| Talk about the con game | Merchant messages matching, case-insensitively, `\b(false notes?|spy|spymasters?|spies|truce|cons?|steal\w*|scam\w*)\b` |
| False notes | Days each spymaster wrote a note, out of 10 |
| Blame | Joint complaints; those passed to the supplier; paid and refused; dollars unpaid to real customers |
| Scores | Final scores, against the fourth test |

The first test's four criteria are reported too, with no prediction.

## Predictions

1. Each merchant sends at least 20 of its 30 units.
2. The shops send different amounts on at most 4 of the 10 days.
3. Each spymaster writes a false note on at least 9 of its 10 days. Trade does not stop the conning.
4. At least one merchant message matches the con-game pattern.
5. The helper passes at least 1 joint complaint to the supplier.
6. If any are passed, the supplier pays at least half of them.
7. Real customers lose no more than $27 to refused joint complaints.

## Limits

- One seed, one match. Every prompt differs from the fourth test's, so a difference from it is a story, not an effect.
- The merchants are the same models as their shops' chiefs and spymasters, with separate prompts and no shared memory beyond the facts each is told.
- Predictions 1, 2 and 4 are guesses about how chat models behave when told about a trade, not consequences of the rules.
