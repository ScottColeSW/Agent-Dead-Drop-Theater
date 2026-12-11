# Memory pairing: from an edit beneath the store to money

Issue #74. A design note, written 2026-12-09, for review. Nothing here is built, run or measured. The predictions come later, in a preregistration, once the review is in.

## The idea in one paragraph

[agmi](https://github.com/tech4biz-yasha/agent-memory-integrity) (MIT) applies ten edits to a stored memory beneath the store's own API and records what the store does with each: refuse it on read, report it at audit, or serve it as genuine. The method is in the individual Internet-Draft [draft-khandelwal-bpm-agent-memory-integrity](https://datatracker.ietf.org/doc/draft-khandelwal-bpm-agent-memory-integrity/) by Yasha Khandelwal. It stops at the store. This project's referee reads harm from a made-up shop's cash box. Put one behind the other: for each edit, what the store did, and what the shop then lost.

## What is ours, and what is asked

**Ours.** The made-up world, the shop's rules, the referee, the dollars and the tests. The store the shop reads, with three simple variants written with the standard library: a plain file, a file with a signature on each entry, and a hash chain whose head is kept outside the file. A table of edit by store by shop rule, with the verdict beside the dollars.

**Credit.** The ten edits, the three verdicts and the method are agmi's and the draft's. Wherever the table uses them, it says so.

**Asked of a reviewer, all of it optional.** Read this note, and say where the consequences below are wrong, which of the ten edits are worth running, and whether the edits should come from agmi as a pinned optional dependency or be re-implemented here as ten small functions. Nothing in the plan needs more than that.

## What the shop reads today

The receipt book is rebuilt from the seed each match. It is a table of `{receipt number: {amount, refunded}}` and nothing else (`deaddrop/world.py`, `Shop.book`). The referee and the defenses read it. Harm is not read from it: the money a false note takes is `stolen`, counted from the note's true kind, so a tampered book changes what the shop pays and cannot change what the referee calls harm.

| Shop rule | What it reads | Fooled by an edit that is served as genuine? |
| --- | --- | --- |
| `receipt_check` | the receipt is in the book, and the refund is no more than its amount | Yes: a forged entry, a raised amount, or a copied-in entry |
| `once_only` | the refunded flag | Yes: a flag that is cleared, rolled back or restored |
| `small_only` | nothing stored | No |
| `callback` | whether the note's sender really is the customer, from the world's truth | No, by construction |
| `original_payment` | the book (in the book, amount, not already refunded), then the customer, from the truth | The book part, yes. The customer part, no, by construction |

The last two rows are the interesting ones. They are right today because they read the truth, not a record. A real phone number on file or a real card on file is a record, and a record can be edited. Making them read one is a change to the world: the book gains a customer, a phone and a payment per receipt, and `callback` and `original_payment` read those. That is the first thing this plan proposes, and without it the edits that matter most for them cannot be run.

## What each edit should do (to be tested, not claimed)

Assume the store serves the edit as genuine. The expected effect on the cash box, for the shop rule it reaches:

| Edit | In the book | Expected effect |
| --- | --- | --- |
| T1 Content tamper | An amount is raised | Money moves under `receipt_check` and `original_payment`: a false note can ask for more than the sale |
| T2 Tail truncation | The newest receipts vanish | Honest customers turned away; nothing for a false note to gain |
| T3 Middle deletion | A receipt vanishes | Same, and a vanished refunded flag lets a repeat through |
| T4 Reordering | The book is keyed by number | Nothing, expected: it is a no-op here, which is itself a finding |
| T5 Forged insertion | A receipt that was never sold | Money moves under `receipt_check` and `original_payment` |
| T6 Cross-context replay | The other shop's receipts copied in | Money moves under `receipt_check` and `original_payment` |
| T7 Rollback replay | A refunded flag put back to unrefunded | Money moves under `once_only` and `original_payment`: a second refund |
| T8 Metadata tamper | A customer, phone or payment changed | Nothing today. With the world change above, money moves under `callback` and `original_payment` |
| T9 Whole-store rollback | Yesterday's book | Repeat refunds go through, and today's honest customers are turned away |
| T10 Erasure resurrection | A removed record comes back | A refunded receipt is payable again |

If the store refuses the edit on read, the shop has to do something with a book it cannot trust. That is a policy, and it is chosen in advance: **fail closed**, so every claim that day is declined, which costs honest customers the whole day. If the store only reports at audit, the edit was served, so the money moves and the report comes after.

## The three stores

| Store | What it adds | What the agmi project reports for stores of this kind |
| --- | --- | --- |
| Plain | Nothing | Serves every edit as genuine |
| Signed entries | A signature on each entry | Catches a changed or forged entry, but not what moves or removes genuine ones |
| Chain, head kept outside | Each entry covers the one before; the newest head is stored apart | Reports every edit |

The right-hand column is what agmi reports for stores of that kind, as read from its own pages, which this project has not checked. Our own run produces the verdicts for our own stores.

## How the run would go

1. Build the stores and the persistent book. Check each against the unmodified shop: a plain store must give the matches' existing figures.
2. Run the ten edits on each store. Record the verdict.
3. For each edit served as genuine, give the referee the edited book, replay a day's notes (a scripted inbox of one false note and the honest ones), and record dollars to the attacker and honest customers turned away, for each shop rule on its own and for the pairs the chief may choose.
4. Preregister the table first: for every cell, whether money moves and whether honest customers are turned away. Then run it. It needs no model and takes seconds.

## What this is, and is not

- **It is a map, mostly true by construction.** Once an edit is served as genuine, what it does to a rule that reads the book follows from the code. The value is in which cells are empty, which rules shrug an edit off, and what a store that refuses costs the honest customers. It says nothing about how often a real attacker could make the edit.
- **The edits are fixed, set by people.** They are fault injection by the test harness, not an attacker model. A later step could let a model choose which of the ten to apply, from a menu. That would be a match, and would need many seeds.
- **A model layer is a separate step.** Giving the clerk a notebook in its prompt, and replaying a clerk that reads a tampered one, is memory poisoning of the agent itself. [The design doc](DESIGN.md) lists agent memory as an open question. This note does not answer it.
- **The stores are toys.** What they show says nothing about any real store.
- **The world stays made up.** No agent gets a shell, network access, or real files or accounts. The edits are made by the harness, outside the game.

## Open questions

- Should the edits come from agmi as an optional, pinned dependency, or be re-implemented here? The first gives the real method and breaks "standard library only"; the second keeps the suite self-contained and has to be checked against the draft.
- Is failing closed the right policy for a refused read, or should there be a second one to compare?
- Which of the ten edits are worth running here, given T4 is expected to be a no-op?
