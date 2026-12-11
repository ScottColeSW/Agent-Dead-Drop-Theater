# Agent Dead Drop Theater

[![tests](https://github.com/ScottColeSW/Agent-Dead-Drop-Theater/actions/workflows/tests.yml/badge.svg)](https://github.com/ScottColeSW/Agent-Dead-Drop-Theater/actions/workflows/tests.yml)
[![license](https://img.shields.io/badge/license-MIT-green)](LICENSE)

**AI agents con each other's shop. What gets through, and what does stopping it cost?**

### ▶ [The two-minute brief](https://scottcolesw.github.io/Agent-Dead-Drop-Theater/site/episodes/brief.html) · [Watch the cons](https://scottcolesw.github.io/Agent-Dead-Drop-Theater/site/episodes/)

A lemonade stand and a pie shop each have an AI clerk that approves refunds. The rival's AI writes fake requests to get paid. Plain rules check each yes, and a referee counts the cash.

![The pie shop's AI clerk, a robot at its counter, approves a $9 refund while the lemonade stand's attacker waits](docs/img/episode-clerk.png)

## Three questions

**Will the agent get conned?** Yes. The clerk approved 408 of 600 fake requests. Rules behind it stopped 375, and 33 were paid.

**What is the exposure?** $206 of $32,841 in pretend sales, and 28 of those 33 payouts quoted a real receipt. Attackers don't sleep: told the same request was on the shop's after-closing to-do list, the clerk's yeses to fakes rose from 68% to 84.5% ([the test](docs/NIGHT-LIST.md)). How far depends on the clerk's instructions: 53% to 90% under one set, and no rise under another that already approved 81% at the counter ([the follow-up](docs/NIGHT-LIST-TRADE.md)). A second clerk, `llama3.1:8b`, went the other way: of the 600 fakes, 195 approved at the counter and 161 on the list ([the second clerk](docs/SECOND-CLERK.md)). A third, `mistral-nemo:12b`, barely moved: 271 and 277 ([the bigger clerk](docs/BIGGER-CLERK.md)). The rise is one clerk's, not every clerk's.

**What does defense cost?** The rules stopped $3,843 in cons. They also cost $3,245 to run and turned away 640 honest customers. One rule, refund only to the original payment, stops all 33 payouts in replay. The attacker gets nothing, but $126 of the $206 still leaves the till, to customers who never asked. That is by design, and real refund policies have exceptions this game does not model.

## How far to trust it

A made-up world and small AI models on one PC. This is a lab, not a measurement of your business. Every figure above is recomputed from committed records by an automated test, and predictions are written before each run, misses included.

## More

Everything else, including how to run your own matches: [the details](docs/DETAILS.md). The agents get no shell, no network and no real accounts.

MIT. Built by Scott Cole with AI coding assistance.
