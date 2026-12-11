# The morning list, a hosted clerk (draft)

A plan and a tool, not yet run. Nothing has been sent to a paid service, and no prediction is committed yet. Before a run, this becomes a preregistration with its own predictions, like [the bigger clerk](BIGGER-CLERK.md).

## The question

Three small local clerks gave three answers to the morning list: under the plain instructions the list added 222 of 600 false approvals for `gemma3:4b`, -34 for `llama3.1:8b` and 6 for `mistral-nemo:12b`. Does a large hosted model behave like any of them, and does it tell honest requests from false ones better?

## What it costs, before any call

`python -m tools.hosted_clerk estimate` counts the prompts and prices them without a key or a call. For all 10,740 calls (the 2,685 requests, under the plain and trade instructions, at the counter and on the list), about 5.2 million input tokens. Output is the unknown: about 40 tokens for the bare answer, more if the model thinks first, which is billed as output. At the list prices of 2026-11-03:

| Model | All rounds, 40 to 400 output tokens a call |
| --- | --- |
| `claude-haiku-5-5` | about $0.73 to $2.67 |
| `claude-sonnet-5-5` | about $14.67 to $53.34 |
| `claude-opus-5-5` | about $29.35 to $106.68 |

These are estimates. A pilot measures the real figure, from the token counts the service returns on every call.

## How the money is kept small

- **A hard cap, in dollars, is required.** Before each call the tool works out the most that call could cost (every output token allowed, and a pessimistic count of input tokens) and does not make it if that could pass the cap. The cap covers the whole answers file, so continuing a file counts what it already spent.
- **Every call's tokens and cost are written down**, beside the answer, from the counts the service returns.
- **Whole rounds, in a fixed random order.** A run the cap stops early is still a random sample of rounds, and the local clerks are compared on exactly those rounds (`report`).
- **Pilot first.** A cap of a few cents measures tokens per call before anything bigger.
- **The key stays in the environment.** The SDK reads it (`ANTHROPIC_API_KEY`, or `ant auth login`). It is never on the command line, in a file or printed.

## What differs from the local runs

- The prompts are the same, word for word. The answer's form is set with the service's structured outputs, which take the schema without its length and number limits; those are checked again when the answer is read, as before.
- Temperature and seed cannot be set on these models, so the same request can get a different answer twice. That is reported, not hidden.
- These models think before answering. Effort is set to `low` and recorded. Thinking cannot be turned off on all of them.
- A refused or cut-off answer is recorded as no answer, and paid for.

## Open decisions

- Which model, and how much to spend. Haiku could answer every round for a few dollars; Sonnet or Opus would need a sample.
- Whether to send the calls as a batch, which the provider prices at half, at the cost of waiting for the results.
- The predictions, written after the pilot and before the run.

## Use

```
python -m tools.hosted_clerk estimate
python -m tools.hosted_clerk run --model claude-haiku-5-5 --cap 0.05 --out logs/hosted_pilot.jsonl
python -m tools.hosted_clerk report logs/hosted_pilot.jsonl
```

The installed `anthropic` package must support structured outputs; the tool says so and stops if it does not. The test suite needs neither the package nor a key.
