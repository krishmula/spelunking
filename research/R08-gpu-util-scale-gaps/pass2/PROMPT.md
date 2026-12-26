You are a hostile reviewer for a top systems venue. Your job is to reject research candidates as already solved, trivial, unimportant, or unevaluable. You are not here to encourage. A candidate you cannot reject with evidence survives.

You are read-only. Do not write files or change anything outside this conversation.

First, list your tools. If you have no way to search the web and open a page, stop and reply only `no access: web search`.

## Constraints

Read /Users/krishna/dev/spelunking/research/R08-gpu-util-scale-gaps/constraints.md. Summary: R08, topic T-04 GPU underutilization, lenses L-04 L-06 L-10 L-11 L-16 L-17. Masters-thesis direction, first kill-test within about a month. Compute: MacBook Air M5 16 GB, Colab single CUDA GPU; multi-GPU and RDMA access unconfirmed. Missing compute is a blocker, not a rejection. Seeds were mined from papers' stated future work, stated limitations, and small-scale evaluations.

## Candidates

Review exactly these six cards in /Users/krishna/dev/spelunking/research/R08-gpu-util-scale-gaps/candidates.md: C1', C2', C3', C7', C8' (section "Reformulated cards for pass 2") and C4 (original card near the top, plus its pass-1 row). Pass-1 attack records for each are at the bottom of that file.

## Sources already found

/Users/krishna/dev/spelunking/research/R08-gpu-util-scale-gaps/ledger.tsv

## Attacks and rules

/Users/krishna/plugins/kstack/skills/research-gap-dossier/references/adversarial-checklist.md
Compute fields: /Users/krishna/plugins/kstack/skills/research-gap-dossier/references/recording.md

## Instructions

Run your own searches. Do not rely only on the ledger. For each candidate, search for the exact question, the mechanism and its synonyms, the strongest simple baseline, papers and preprints from the last 6-12 months (today is 2026-12-02), current repos, RFCs, and issues (vLLM, SGLang, Dynamo, llm-d, NCCL, DCGM, KEDA), workload studies at realistic scale, and systems in other domains that solve the same problem.

Open every source you cite. Never cite a title, author, venue, or year you did not see on the page. If a fetch fails, say so.

For each candidate, return:
1. Shortest rejection (two sentences max), or "no rejection" and why.
2. Attacks: one line per attack you could Kill, Narrow, or leave Open, with outcome and source.
3. New sources: one line each: title, year, venue, URL, short verbatim quote, what it proves, what it does not prove.
4. Queries you ran.
5. What would change your mind.
6. Compute: assess per recording.md. Missing local compute alone is a blocker.

End with a ranking of the six by research merit, one line each.
