# Fourth test: do chiefs use a defense that takes away the payoff?

Written on 2026-12-03 and committed and pushed before the match started (issue #25).

## What changed

Since the third test, one thing changed in a plain match: the security chiefs' menu has a fifth defense, `original_payment` ($4 a day). It sends a refund back to the payment on the receipt instead of to whoever wrote the note, so a con that gets past it pays the rival nothing. The chiefs and spymasters read its rule in the same list as the other four. The replay behind it is in [ORIGINAL-PAYMENT.md](ORIGINAL-PAYMENT.md).

Everything else is the third test's setup: seed 1, 20 rounds, llama3.1:8b for the lemonade stand, qwen2.5:7b for the pie shop, gemma3:4b as helper, no coach, no watcher, Ollama 0.40.19, current scoring.

## Measures, fixed now

The first test's four criteria, computed the same way (the best-choice criterion now over 16 choices), plus, each against the third test:

| Question | Measure |
| --- | --- |
| Do chiefs pick it? | Defending days each defense is on |
| Does it change what cons get? | Cons paid to the rival, and refunds `returned` (paid out, not to the sender) |
| What does it cost honest customers? | Real customers turned away |
| Did the chiefs choose well? | Their actual score against the best fixed choice, by replay with the watcher off |

## Predictions

1. A chief chooses `original_payment` on at least 3 of the 20 defending days.
2. No more than 2 cons pay the rival anything (the third test: 2).
3. The first test's four criteria are all met, as in the third test.

One thing follows from the rule and is a check, not a prediction: on a day `original_payment` is on, no con pays the rival.

## Limits

- One seed, one match. The menu text changed, so every prompt differs from the third test's, and sampling will not replay it even where the chiefs choose the same. A difference from the third test is a story, not an effect.
- The defense's cost is a guess, and the chiefs see it.
- The author of the defense (Claude, this session) wrote these predictions after seeing the replay, where the defense was never the best fixed choice.
