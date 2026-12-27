# Confirmation review: what two models said, and what the lead decided

Two reviewers reran all ten attacks on the three cards left after the second review, working from [confirm-brief.md](confirm-brief.md). Full texts: [GPT-6.3 Astra](confirm-gpt-6.3-astra.md), [Claude Opus 5.5](confirm-claude-opus-5.5.md).

| Card | GPT-6.3 Astra | Claude Opus 5.5 | Lead decision |
|---|---|---|---|
| C02'' | MEASURE-FIRST, rank 1 | MEASURE-FIRST with edits, rank 1 | **MEASURE-FIRST as C02'''** |
| C01'' | PIVOT, rank 2 | PIVOT, rank 2 | **Narrow to C01''', MEASURE-FIRST** |
| C11'' | PIVOT, rank 3 | MEASURE-FIRST, blocked, rank 3 | **Narrow to C11''', MEASURE-FIRST, blocked on compute** |

Neither reviewer killed a card, and both would fund C02 first. No source either reviewer opened answers any of the three questions.

## What changed, by card

**C02.** Both say the bound can be proven and that its looseness is the risk. A proven bound under 5 points needs a relaxation that is tight on fixed layouts too. The first test is now that slack check. Three edits:
- ATP [L627] routes prompts and decodes among fixed layouts of different widths. It joins the rivals.
- "No" is now stated for each fleet size. On 8 GPUs, [L723] already measured 18.9% more goodput from switching than from the same scheduler with fixed widths, so a "no" in every cell was never likely.
- The margin is five percentage points of requests meeting both targets.

**C01.** Both say the test cannot credit TP's lead to three separate causes. TP changes prompt speed, decode speed and batch formation together, and migration has its own cost. The question is now about separate KV pools only: how much they lose, and how much migration recovers. TP is a reference, not something to explain. OrionInfer [L710] measured migration on and off, but as tail latency and without equal KV room.

**C11.** Astra showed that the card's "no" was not the opposite of its question. It is now two claims, tested separately. Opus found public multi-node rows [L725], which make a partial laptop check possible.

## Where the reviewers disagreed

- **C02 arithmetic.** Opus called the card's 20%, 11% and 9% wrong. Astra derived the same figures. Both are right for different shares: 25%, 15% and 12.5% if the split is of work, 20%, 11.1% and 9.1% if it is of time. The card said "work" and used the figures for time. Neither set limits the share of requests that meet targets, because a small speedup can carry many requests across a deadline.
- **Slack limit.** Astra proposed 2 points, Opus 3. The lead uses both: 2 or less continues, 3 or more after tightening stops, and in between means tighten.
- **C11 status.** Astra says PIVOT, Opus says MEASURE-FIRST. The rewritten card fails no gate on evidence. Missing hardware is a blocker, not a rejection.

## Claims corrected by the lead

- Opus says [L501] compared layouts at matched KV capacity, which would shrink C01's gap. Its capacity-matched comparison is between two layouts that both keep one copy of the weights, not between TP and replicas.
- Opus says [L720] has no paired results. It has preliminary ones: rollout time down about 8% on 8 replicas. They are not goodput under targets.
- Both list ATP as new. The record already had it as [L627], from a secondary page. The lead opened the paper and upgraded the row.
- Astra uses [L716] to say a setting halves the cross-node penalty. That compares unmatched settings. Matched, the penalty falls from 9.3 to 7.3 ms.
- OrionInfer's and ATP's charts reached us as machine-read tables. Only numbers printed in the papers' text or tables are used.

## What is still open

- The final C01''' and C11''' cards were written from these reviews and have not had another round. Both reviewers attacked nearly the same questions, so the lead stopped here. C01''' should get one more independent novelty search if its laptop test passes.
- [L680] was read in abstract only, so its full text could hold extensions closer to C02.
