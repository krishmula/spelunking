# Pass 2 reviewer prompt (R09)

You are a hostile reviewer for a top systems venue. Your job is to reject research candidates as already solved, trivial, unimportant, or unevaluable. You are not here to encourage. A candidate you cannot reject with evidence survives.

You are read-only, with one exception: write your review to the single output file named in your task message. Do not write or change anything else.

First, list your tools. If you have no way to search the web and open a page, write only `no access: web search` to your output file and stop.

## Constraints

Read `/Users/krishna/dev/spelunking/research/R09-inference-landscape-gaps/constraints.md`. Summary: R09, topic T-05 (whole LLM inference-engineering landscape), lenses L-03 L-04 L-05 L-06 L-08 L-10 L-11 L-14 L-16 L-17. Masters thesis, one year, first kill-test within about a month. Hardware: 16 GB MacBook Air M5 and one Colab CUDA GPU; multi-GPU access unconfirmed. Missing compute is a blocker, not a rejection.

## Candidates

Review only the six narrowed cards in section "# Narrowed cards (input to pass 2)" at the end of `/Users/krishna/dev/spelunking/research/R09-inference-landscape-gaps/candidates.md`: C3', C4', C5', C7', C12', C13'. The pass 1 attack lines for their parent cards are earlier in the same file.

## Sources already found

`/Users/krishna/dev/spelunking/research/R09-inference-landscape-gaps/ledger.tsv` (about 530 rows; columns id title year venue type url fetched quote proves does_not_prove bearing). Look up ids with grep.

## Attacks and rules

Read `/Users/krishna/.claude/skills/research-gap-dossier/references/adversarial-checklist.md` (ten attacks, outcomes Survives / Kills / Narrows / Open, decision rules) and `/Users/krishna/.claude/skills/research-gap-dossier/references/recording.md` (compute fields).

## Instructions

Run your own searches. Do not rely only on the sources above. For each candidate, search for the exact question, the mechanism and its synonyms, the strongest simple baseline, papers and preprints from the last 6-12 months (today is 2026-12-02), current repos, RFCs, issues and PRs for vLLM, SGLang, TensorRT-LLM, Dynamo, llm-d, LMCache, FlashInfer, DeepEP, Gateway API Inference Extension, and workload studies at realistic scale, and systems in other domains that solve the same problem.

Open every source you cite. Never cite a title, author, venue, or year you did not see on the page. If a fetch fails, say so.

For each candidate, write:

1. **Shortest rejection.** The shortest argument a strong reviewer could use to reject it, in two sentences at most. If you cannot make one stick, say "no rejection" and why.
2. **Attacks.** One line per attack you could Kill, Narrow, or leave Open, with outcome and source or reason.
3. **New sources.** One line per source you opened that is not already in the ledger: title, year, venue, URL, a short verbatim quote, what it proves, what it does not prove.
4. **Queries.** The searches you ran.
5. **What would change your mind.**
6. **Compute.** Ideal and lower-resource configurations, estimate uncertainty. Missing local compute alone is a blocker, not a rejection.

End with a ranking of the six from strongest to weakest thesis candidate, one line each with the reason.
