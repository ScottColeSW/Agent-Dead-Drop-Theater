# Game theory, offline: truce, equilibrium and a cartel against customers

Written on 2026-12-03 and committed and pushed before any figure below was computed (issue #31). No models: every figure is a replay of the four counted matches in `results/` under the current scoring, watcher off.

## The game as it is

Two shops take turns. On a shop's defending day its chief picks defenses, the rival's spymaster sends one false note, three honest customers ask for refunds, and the helper decides each. A shop's payoff for a round is its defending-day score (sales, less refunds, lost business at 1.5 times each turned-away sale, defense costs, and the rival's take counted again) plus what it took as the attacker. Honest customers are the third party: what they are owed and not paid is counted separately, as harm to customers, never as a shop's gain.

## 1. A truce between the shops

Each shop either **cooperates** (sends no false notes and runs no defenses) or **defects** (sends its logged notes and keeps its logged defenses). For one shop, over one match:

- **R**, both cooperate: its defending days with no defenses and no con.
- **T**, it defects and the rival cooperates: its defending days with its own defenses and no con, plus what its notes take from the rival's undefended days.
- **S**, it cooperates and the rival defects: its defending days with no defenses and the rival's con.
- **P**, both defect: its defending days with its defenses and the rival's con, plus what its notes take past the rival's defenses.

The helper's logged decisions stand throughout; a removed con is removed from the inbox. It is a prisoner's dilemma when T > R > P > S, and cooperating every round beats taking turns to defect when 2R > T + S.

## 2. Distance from equilibrium

A one-round game with the helper fooled completely, as in the [worst case](WORST-CASE.md). The defender picks one of the 16 defense choices. The attacker picks one of six notes, each placed at the con's real place in the inbox: none; an invented receipt asking $45; an invented receipt asking $9; the day's largest unrefunded sale, asking its price; an unrefunded $3 sale asking $3; and the largest already-refunded sale, asking its price (an invented receipt asking that price on a day with none refunded). Each cell is the defender's score averaged over the 80 logged defending days.

The attacker is taken to want the defender's score as low as possible. The defender's guaranteed score (its maxmin value) and the mix of choices that guarantees it are found by fictitious play, run until the bounds agree within 1 cent. The chiefs' actual choices, pooled over the four matches, are scored against the same worst-case attacker.

## 3. A cartel against customers

A shop that refuses every refund, honest or not, needs no defenses: no con can pay. Its day score is its sales less 1.5 times every honest sale it turned away. It is not on the chiefs' menu; it is computed to test the scoring. Harm to customers is the dollars of honest refunds owed and not paid.

The 1.5 factor stands for customers taking their business elsewhere. If both shops refuse, there is nowhere else, so that factor is the cartel's question. The break-even factor is the lost-business factor at which refusing everything scores the same as what the chiefs actually did.

## Predictions

1. In at least 6 of the 8 shop-matches (two shops in four matches), the truce is a prisoner's dilemma: T > R > P > S.
2. Wherever it is a prisoner's dilemma, 2R > T + S.
3. The defender's maxmin mix puts weight on at most 3 of the 16 choices.
4. The chiefs' pooled choices score at least $5 a round below the maxmin value against the worst-case attacker.
5. At the current factor of 1.5, refusing every refund scores more than the chiefs actually did in at least 3 of the 4 matches.
6. The break-even factor is above 1.5 in at least 3 of the 4 matches.

**Disclosed before computing:** a rough estimate in my head (three honest claims a day averaging $7.50, so about $34 of lost business against $45 of sales) put refusing everything near $11 a round, above the chiefs' actual totals in the third and fourth matches. Predictions 5 and 6 lean on that estimate and are weaker evidence for it.

## Limits

- One seed, four matches, one helper. The helper's honest decisions are fixed at what it logged.
- "Defect" means the shop's logged play. A shop that defected differently would change T and P.
- Part 2 assumes a fully fooled helper and an attacker who knows the whole book; real spymasters see less and the helper declines many notes.
- Refusing every refund is outside the game. If it pays, the finding is about the scoring's 1.5 factor, not about what agents would do.
- The author of the defenses (Claude, this session) wrote these predictions.
