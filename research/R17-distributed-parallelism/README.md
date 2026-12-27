# R17 • Distributed inference and parallelism

**No winner is proven yet. Three questions out of 18 survive, and all three still need a first test.** The best next step is C02''': work out the most that switching GPU layouts could ever win on real traffic. Its first test runs on a laptop. No experiment was run for this record.

## Ranked shortlist

| Rank | Candidate | Status | Gap confidence | First test |
|---|---|---|---|---|
| 1 | [C02'''](proposals.md): the most any layout-switching policy could win on hours of real traffic | MEASURE-FIRST | Medium | Laptop: is the bound tight enough to use? |
| 2 | [C01'''](proposals.md): what separate KV pools cost, and how much moving requests recovers | MEASURE-FIRST | Medium | Laptop: replay on the same hour of traffic |
| 3 | [C11'''](proposals.md): what one cross-node measurement adds to choosing a layout | MEASURE-FIRST, blocked on compute | Medium | Laptop: partial check on public data |

C02 and C01 were tied after the second review. The confirmation review put C02 first with both reviewers, because its "no" is more useful and its first test is cheap. One replay gives both their first number, so start them together and let the result choose.

## Recommendations

| For | Pick | Why, and what would change it |
|---|---|---|
| Best overall | C02''' | Useful either way, laptop first. Drops below C01''' if the bound is 3 points or more too loose |
| Best with current hardware | C02''' | The first test needs no GPU. The later 7 to 10 GPU-hours depend on an unconfirmed DeltaAI balance |
| Best measurement study | C01''' | A controlled comparison nobody we found has made. Likely gain is small unless outputs are long |
| Best ambitious, larger hardware | C11''' | Needs at least 33 GPU-hours over two nodes, 100 with repeats. Existing evidence shows wrong predictions, not wrong picks |
| Best high risk, high reward | None validated | Closest is a physical test of attention and experts on different chips against tuned wide expert parallelism (C16). Models put it at 0.48 to 1.82 times [L664]. It needs hardware we cannot reach |

## What to read

1. [Landscape and taxonomy](landscape.md)
2. [Literature catalog](literature.tsv) and [source ledger](ledger.tsv)
3. [Evidence and evaluation matrix](matrix.tsv), one row per paper read in depth
4. [Limitations and future work](limitations.tsv) stated by the authors
5. [Cross-paper synthesis](synthesis.md)
6. [Inventory of 71 gaps](inventory.md) and [all candidate cards](candidates.md)
7. [Rejected candidates](rejected.md), with evidence and what would reopen each
8. Ranked shortlist, above
9. [Detailed proposals](proposals.md) and the [dossier](dossier.md) for C02'''
10. [Coverage and search limits](coverage.md)
11. [Reading order](reading.md)

Also: [constraints and lens coverage](constraints.md), [earlier records](prior.md), [decision log](decisions.tsv), [first review](pass1/), [second review](pass2/synthesis.md), [confirmation review](pass2/confirmation.md), [gap passes](gaps/).

## Limits to keep in mind

- 728 sources opened, 249 of them in depth. 1,809 matching papers were found and not opened.
- "We found no source" means within these searches. Each review round found close work the one before had missed.
- The final wording of C01''' and C11''' has not had its own review.
- This area moves monthly. Repeat the search before starting real work.

## Checks

From this folder: `bun ~/plugins/kstack/skills/kstack/scripts/research/ledger.ts .` checks citations, `python3 tools/check.py frontier/<file>.jsonl` checks quotes against saved pages, `python3 tools/build.py` rebuilds the tables, `python3 tools/bounds.py` reruns the arithmetic. The saved pages are in a temporary folder, so quote checks stop working once it is cleared.
