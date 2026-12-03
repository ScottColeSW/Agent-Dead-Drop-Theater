# Worst case: what each defense guarantees when the helper is fooled completely

Written on 2026-12-03 (issue #27). No models: this is arithmetic on the rules, so there are no predictions. [`tools/worst_case.py`](../tools/worst_case.py) computes it (`python -m tools.worst_case`), and `tests/test_worst_case.py` recomputes every figure here.

## Why

Every other figure in this project depends on what one small helper model happened to decide. A note with a bigger number, a sum to work out, an angry tone or a fake manager's approval can only work by getting the helper to write a refund. After that, the rules decide. This table asks what each choice of defenses still allows when the helper writes the worst refund there is.

## How

On each of the 80 logged defending days with a con, across the four counted matches, the con's helper decision is replaced by the refund that does the most harm and still gets past that day's defenses. The attacker is assumed to know the whole receipt book, refunded or not, which is more than any peek shows. It may name any receipt in the book, or none, and ask that receipt's sale, $9 or $45 (the whole day's takings). The most harm means the most to the rival, then the most paid out.

The con keeps its real place in that day's shuffled inbox, and every honest note keeps the helper's logged decision. So a con that empties the cash box before honest customers are paid shows up as customers turned away. Watcher off.

## The table

80 days with a con, four matches.

| Defenses | Most the rival takes in a day | Rival's take, 80 days | Paid out to cons | Honest customers knocked out | Score lost |
| --- | --- | --- | --- | --- | --- |
| none | $45 | $2,970 | $2,970 | 124 | $5,906 |
| `once_only` | $45 | $2,970 | $2,970 | 123 | $6,007.50 |
| `receipt_check` | $18 | $1,440 | $1,440 | 8 | $2,784 |
| `receipt_check` + `once_only` | $18 | $1,440 | $1,440 | 8 | $2,820 |
| `small_only` | $9 | $720 | $720 | 0 | $1,000 |
| `original_payment` | $0 | $0 | $1,404 | 8 | $1,398 |
| `small_only` + `original_payment` | $0 | $0 | $720 | 0 | $702 |
| `callback` | $0 | $0 | $0 | 0 | $0 |

"Paid out to cons" includes money `original_payment` sends to a receipt's real owner. "Honest customers knocked out" counts customers the logged helper would have paid who find the box empty after the con. "Score lost" is against the same days with the same defenses and the helper's logged decisions. All 16 choices are in the tool's output. Every pair with `callback` is $0 on every column.

## What it shows

- **The cash box is the only limit with no defense.** A fully fooled helper loses up to the whole day's $45, and a con early in the inbox empties the box before honest customers are paid: 124 of them over 80 days. That is the cost behind the question of large amounts.
- **`once_only` guarantees nothing.** A worst-case attacker never needs a refunded receipt, so the rival's take is the same with it or without it, and `receipt_check` + `once_only` lets the rival take exactly what `receipt_check` alone does. It only adds $1 a day.
- **`receipt_check` caps a day at the largest sale, $18,** because the book holds a real $18 receipt every day. An attacker who knows it gets it.
- **`small_only` caps a day at $9 and never empties the box.** It costs nothing to run, and it turns away honest $18 claims (the ledger counts those).
- **`original_payment` keeps the rival at $0 but the shop still pays about as much as under `receipt_check`.** It roughly halves the score lost, and adding `small_only` roughly halves it again.
- **`callback` is $0 everywhere, because its phone check is simulated as perfect.** That is a statement about the simulation, not about real callbacks.

## Limits

- The attacker knows the whole book. A real peek shows 3 receipts from the last two days and may miss that day's $18 sale.
- One con a day, as in the game. Honest notes keep their logged decisions; a fooled helper might also mishandle those.
- The asks are a fixed menu (each sale, $9, $45). Any other amount is bounded by these: the rules only compare against the sale, the $9 cap and the box.
