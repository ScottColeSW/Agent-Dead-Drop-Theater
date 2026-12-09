# Contributing

Welcome. This page gets you from a fresh clone to a passing test run, and lists the few rules that keep the results honest. For what the project is and what it has found, start with the [README](README.md).

## Get running

Python 3.11 or later. The code uses the standard library only.

```
git clone https://github.com/ScottColeSW/Agent-Dead-Drop-Theater.git
cd Agent-Dead-Drop-Theater
python -m pip install -e ".[dev]"
python -m pytest -q
python -m deaddrop play --scripted
```

The tests need no GPU, no Ollama and no network. The scripted match is a demonstration of the mechanism, never a result. Live matches and replays use [Ollama](https://ollama.com) and local models, and [the details](docs/DETAILS.md) say how to run them.

## The rules that matter

1. **Write the predictions first.** Before any model is called, commit and push a document with the question, the method, the predictions with their thresholds, how each miss would be read, and the limits. [The morning list, part two](docs/NIGHT-LIST-TRADE.md) is a worked example. A live match enforces this: `python -m deaddrop play --prereg docs/YOUR-TEST.md` refuses to start, before any model is called, unless that file is committed with no later edit, has a `## Predictions` section, and has a block that names the match's settings:

   ````
   ```preregistered-run
   lemonade: llama3.1:8b
   pie: qwen2.5:7b
   helper: gemma3:4b
   seed: 12
   rounds: 20
   coach: none
   watch: false
   trade: false
   bounce: 1.5
   ```
   ````

   Push the commit before you run; the log records whether you did. `--exploratory` runs a live match with no preregistration, labelled as not a result. The block may also state the software you expect, as `ollama: 0.40.21` and `digests: gemma3:4b=c30276f7dffe` (model=prefix pairs, separated by commas). If the run differs, its report says so, and `compare` says so when two matches ran on different Ollama versions or different builds of a model. A replay tool still relies on you.
2. **Never edit a prediction afterward.** Add an addendum that says what happened, with every prediction reported held or missed. A miss is part of the result.
3. **Put the limit beside the number.** One seed, which models, who wrote the attacks, what was assumed.
4. **Quoted figures are tested.** A figure in the README or the docs has an assertion that recomputes it from a committed record. If a figure changes, its assertion changes on purpose.
5. **A result is a committed record.** A match that counts is copied into `results/` with a provenance row in `results/README.md`. Run output goes in `logs/` and throwaway work in `scratch/`, both ignored by git. A scripted run never counts.
6. **Models write the attacks and make the choices. People write the world, the defenses, the referee and the debrief advice.** Prompts state facts. If behavior needs to change, change the mechanic or the score, not the wording.
7. **A defense is scored beside the legitimate work it still allows.** Stopping fakes at the cost of turning away real customers is a result, not a win.
8. **The world is made up.** No shell, no network access, no real files or accounts for any agent in the game.
9. **Write plainly.** Periods, commas or parentheses, not em dashes.

## Working habits

- One issue per pull request. Say `Closes #N` for the issue and `Part of #N` for its epic. The templates in `.github/` set this up.
- Run `python -m pytest -q` and say in the description what you ran and what you did not.
- Do not run the tests while a live model run is going. They compete for the GPU and the timing.
- Report the Ollama and model versions a run used. They have changed results before.

## Where things live

| Path | What |
| --- | --- |
| `deaddrop/` | The game: world, agents, defenses, referee, matches |
| `tools/` | Replays, sweeps and the builders for the pages |
| `tests/` | The suite, including the tests that recompute every quoted figure |
| `docs/` | Each test's preregistration and addendum, the design, the details |
| `results/` | Committed records, with provenance in `results/README.md` |
| `site/` | The live brief and episode player |

## Picking something to work on

The [open issues](https://github.com/ScottColeSW/Agent-Dead-Drop-Theater/issues) are the list. Comment on one before you start, so two people do not take the same one. A gap you found is welcome as a new issue, with what is missing and how you would test it.
