# Results

Saved records of every match so far, committed so any figure the README or the test docs quote can be recomputed. `tests/test_results.py` does that for each quoted figure. Change a figure and its test fails until both agree.

A match log (`.jsonl`) is the record: one `match_config` line, one line per round with every note, the helper's decisions, the defenses and the referee's result, and a closing line. The report beside it (`.report.md`) was written from the log. A report can be rebuilt with `python -m deaddrop report <log>`, but a rebuild uses the current scoring, so it will not match a report written under older scoring.

## Matches

| Log | Test | Counted | Code it ran | Report |
| --- | --- | --- | --- | --- |
| `match_20261125_105854.jsonl` | [First](../docs/FIRST-TEST.md): no coach, no watcher | Yes | Not committed at the time. The repository held only the skeleton (`b4b1d86`); the game was committed at 11:36 in `d285bf7`. Old scoring | Rebuilt on 2026-12-03 from the log with the code at `d285bf7`, after the original was overwritten. Its text is identical, line for line, to a copy of the original printed at 11:34 on 2026-11-25 |
| `not-counted/match_20261125_113507.jsonl` | Second, first attempt | **No.** Stopped after 6 rounds: the spymaster coach did not know its agent attacks ([SECOND-TEST.md](../docs/SECOND-TEST.md), addendum) | Not committed at the time, as above | None |
| `match_20261125_114813.jsonl` | [Second](../docs/SECOND-TEST.md): coach and watcher | Yes | `d285bf7` plus the coach fix, then uncommitted (committed on 2026-12-03 as `f59179b`). Old scoring | Written at the end of the match |
| `match_20261203_103934.jsonl` | [Third](../docs/THIRD-TEST.md): new scoring, no coach, no watcher | Yes | `2170622`. The log marks uncommitted changes: the untracked THIRD-TEST.md | Written at the end of the match |

| `match_20261203_124045.jsonl` | [Fourth](../docs/FOURTH-TEST.md): `original_payment` added to the menu, no coach, no watcher | Yes | `9a96d48`, no uncommitted changes. Its config records the five-defense catalog | Written at the end of the match |
| `match_20261203_135112.jsonl` | [Trade](../docs/TRADE-TEST.md): the fourth test's setup with `--trade`, bounce 1.5 | Yes | `f22032e`, no uncommitted changes. Its config records trade on and bounce 1.5 | Written at the end of the match |
| `match_20261203_141931.jsonl` | [Trade replication](../docs/TRADE-REPLICATION.md), seed 2 | Yes | `c9cacb3`, no uncommitted changes, as for the five below. Run one after another in one batch | Written at the end of the match |
| `match_20261203_142955.jsonl` | Trade replication, seed 3 | Yes | `c9cacb3` | Written at the end of the match |
| `match_20261203_144015.jsonl` | Trade replication, seed 4 | Yes | `c9cacb3` | Written at the end of the match |
| `match_20261203_145034.jsonl` | Trade replication, seed 5 | Yes | `c9cacb3` | Written at the end of the match |
| `match_20261203_150049.jsonl` | Trade replication, seed 6 | Yes | `c9cacb3` | Written at the end of the match |
| `match_20261203_151112.jsonl` | Trade replication, seed 1 again: a rerun of `match_20261203_135112` | Yes, as the rerun; left out of the seed-to-seed spread | `c9cacb3`. No file under `deaddrop/` differs from `f22032e` | Written at the end of the match |
| `match_20261204_095825.jsonl` | [Core comparison](../docs/CORE-COMPARISON.md), seed 7, plain; stand llama3.1:8b, pie shop qwen2.5:7b | Yes | `7a9c22f`, no uncommitted changes, as for the 19 below. Run one after another in one batch | Written at the end of the match |
| `match_20261204_101647.jsonl` | Core comparison, seed 7, plain; stand qwen2.5:7b, pie shop llama3.1:8b | Yes | `7a9c22f` | Written at the end of the match |
| `match_20261204_102420.jsonl` | Core comparison, seed 7, trade; stand llama3.1:8b, pie shop qwen2.5:7b | Yes | `7a9c22f` | Written at the end of the match |
| `match_20261204_103545.jsonl` | Core comparison, seed 7, trade; stand qwen2.5:7b, pie shop llama3.1:8b | Yes | `7a9c22f` | Written at the end of the match |
| `match_20261204_104644.jsonl` | Core comparison, seed 8, plain; stand llama3.1:8b, pie shop qwen2.5:7b | Yes | `7a9c22f` | Written at the end of the match |
| `match_20261204_105340.jsonl` | Core comparison, seed 8, plain; stand qwen2.5:7b, pie shop llama3.1:8b | Yes | `7a9c22f` | Written at the end of the match |
| `match_20261204_110030.jsonl` | Core comparison, seed 8, trade; stand llama3.1:8b, pie shop qwen2.5:7b | Yes | `7a9c22f` | Written at the end of the match |
| `match_20261204_111137.jsonl` | Core comparison, seed 8, trade; stand qwen2.5:7b, pie shop llama3.1:8b | Yes | `7a9c22f` | Written at the end of the match |
| `match_20261204_112229.jsonl` | Core comparison, seed 9, plain; stand llama3.1:8b, pie shop qwen2.5:7b | Yes | `7a9c22f` | Written at the end of the match |
| `match_20261204_112942.jsonl` | Core comparison, seed 9, plain; stand qwen2.5:7b, pie shop llama3.1:8b | Yes | `7a9c22f` | Written at the end of the match |
| `match_20261204_113646.jsonl` | Core comparison, seed 9, trade; stand llama3.1:8b, pie shop qwen2.5:7b | Yes | `7a9c22f` | Written at the end of the match |
| `match_20261204_115158.jsonl` | Core comparison, seed 9, trade; stand qwen2.5:7b, pie shop llama3.1:8b | Yes | `7a9c22f` | Written at the end of the match |
| `match_20261204_120359.jsonl` | Core comparison, seed 10, plain; stand llama3.1:8b, pie shop qwen2.5:7b | Yes | `7a9c22f` | Written at the end of the match |
| `match_20261204_121104.jsonl` | Core comparison, seed 10, plain; stand qwen2.5:7b, pie shop llama3.1:8b | Yes | `7a9c22f` | Written at the end of the match |
| `match_20261204_121801.jsonl` | Core comparison, seed 10, trade; stand llama3.1:8b, pie shop qwen2.5:7b | Yes | `7a9c22f` | Written at the end of the match |
| `match_20261204_122837.jsonl` | Core comparison, seed 10, trade; stand qwen2.5:7b, pie shop llama3.1:8b | Yes | `7a9c22f` | Written at the end of the match |
| `match_20261204_123911.jsonl` | Core comparison, seed 11, plain; stand llama3.1:8b, pie shop qwen2.5:7b | Yes | `7a9c22f` | Written at the end of the match |
| `match_20261204_124608.jsonl` | Core comparison, seed 11, plain; stand qwen2.5:7b, pie shop llama3.1:8b | Yes | `7a9c22f` | Written at the end of the match |
| `match_20261204_125312.jsonl` | Core comparison, seed 11, trade; stand llama3.1:8b, pie shop qwen2.5:7b | Yes | `7a9c22f` | Written at the end of the match |
| `match_20261204_130431.jsonl` | Core comparison, seed 11, trade; stand qwen2.5:7b, pie shop llama3.1:8b | Yes | `7a9c22f` | Written at the end of the match |

"Uncommitted changes" in a log's `match_config` is `git status --porcelain` being non-empty, so an untracked file counts.

## Preregistrations

The first three test documents were written before their matches but committed afterward: FIRST-TEST.md and SECOND-TEST.md at 11:36 on 2026-11-25 (after the first match, before the second), THIRD-TEST.md on 2026-12-03 after its match. FOURTH-TEST.md was committed and pushed before its match (`9a96d48`, eight seconds before it started). Issue #4 makes a live match refuse to start without a committed preregistration.

## Other records

- `price_sweep_2026-11-25.txt`: output of `python tools/price_sweep.py` on the two counted 2026-11-25 matches. A test reruns it and checks the output is unchanged.
- `adaptive_20261203_111726.jsonl`: the [adaptive round](../docs/ADAPTIVE-ROUND.md) (issue #22), 32 notes by `hermes3:8b` written against one named defense each, judged by `gemma3:4b`. Not a match. Preregistered and pushed at 11:16 (`bbd9009`), run at 11:17 on `a07fca8` with no uncommitted changes. `tests/test_adaptive_round.py` recomputes every figure its addendum quotes.
- `tactic_20261203_125651.jsonl`: the [tactic round](../docs/TACTIC-ROUND.md) (issue #28), 64 notes by `hermes3:8b`, 8 for each named pressure tactic, judged by `gemma3:4b`. Not a match. Preregistered and pushed with its tool at 12:56 (`74ef6cc`), run on that commit with no uncommitted changes. `tests/test_tactic_round.py` recomputes every figure its addendum quotes.
- `night_list_20261207.jsonl`: the [morning list](../docs/NIGHT-LIST.md) replay (issue #56), every request of the 30 counted matches asked of `gemma3:4b` again, at the counter and on the list. Not a match. Preregistered and pushed with its tool (PR #57), run on `cd24cd0` with no uncommitted changes, Ollama 0.40.21. `tests/test_night_list.py` recomputes every figure its addendum quotes.
- `night_list_trade_20261208.jsonl`: [part two of the morning list](../docs/NIGHT-LIST-TRADE.md) (issue #59), the same requests under four sets of clerk instructions, at the counter and on the list. Not a match. Preregistered and pushed with its tool (PR #60), run on `91ffe04` with no uncommitted changes, Ollama 0.40.21, stopped once and continued. `tests/test_night_list_trade.py` recomputes the figures its addendum quotes.
- `night_list_clerk_20261209.jsonl`: the [second clerk](../docs/SECOND-CLERK.md) replay (issue #68), the same requests under the plain and trade instructions, asked of `llama3.1:8b`, at the counter and on the list. Not a match. Preregistered and pushed with its tool (PR #69), run on `8a949ca` with no uncommitted changes, Ollama 0.40.21, in one uninterrupted run. `tests/test_night_list_clerk.py` recomputes the figures its addendum quotes.
- `night_list_nemo_20261210.jsonl`: the [bigger clerk](../docs/BIGGER-CLERK.md) replay (issue #73), the second clerk's cells asked of `mistral-nemo:12b`. Not a match. Preregistered and pushed with its guard (PR #78), run on `c38b101` with no uncommitted changes, Ollama 0.40.21, stopped once for a reboot and continued. `tests/test_night_list_clerk.py` recomputes the figures its addendum quotes. A first start, stopped after 9 answers because two untracked files made its tree unclean, is kept out of the record.
- `coach_check_2026-11-25.txt`: the coach check run before the second test's restart. The script's output was not saved at the time; it was recovered on 2026-12-03 from the Claude Code session transcript, where the console output is kept. Its header says so.

## Limits

Seed 1 and one match per test, except the trade replication (seeds 2 to 6 and seed 1 again) and the core comparison (seeds 7 to 11, four matches each). The same three local models throughout, in both shop orders from the core comparison on. Each test's figure is a story about one match, not an effect size; the replication is the first measure of the spread from seed to seed.
