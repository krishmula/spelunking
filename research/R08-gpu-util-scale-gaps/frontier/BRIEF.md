# Frontier sweep brief (R08)

You are one of six parallel sweeps for a research-gap search on GPU underutilization (topic T-04). The goal is a masters-thesis direction. Your job is evidence collection, not ideation.

## What to extract

For each paper in your cluster, open the paper itself (prefer `arxiv.org/html/<id>` or the PDF; conference pages are fine) and record:

1. **Eval scale.** GPU model, number of GPUs, number of nodes, interconnect, largest model, whether workloads are real production traces or synthetic. Quote the evaluation-setup sentence.
2. **Stated limitations.** Verbatim, from the limitations / discussion / threats section.
3. **Stated future work.** Verbatim.
4. **Scale-sensitivity judgment.** Does the mechanism's benefit plausibly change with more GPUs, more nodes, more tenants, more models, larger models, or real arrival patterns? If the paper evaluated at small scale (one GPU, one node, fewer than ~8 GPUs, toy models, or synthetic arrivals only) and the benefit is scale-sensitive, say exactly which effect is untested and why it might shrink or grow.
5. **Follow-up check.** For the 3 most promising seeds in your cluster, run at least two searches for later work (2025-2026 papers, vLLM/SGLang/TensorRT-LLM/Dynamo/Kubernetes issues or RFCs) that already did the named future work or the scaled evaluation. Open what you find and record it.

## Rules

- Only a page you opened counts. `fetched` = 2026-12-02 and `quote` = a short verbatim passage from that page. A search snippet is not a read. If a fetch fails, record `fetched` as `unverified` with an empty quote, and say so.
- Never write a title, author, venue, or year you have not seen on the source.
- Prefer papers from 2024 to 2026; include at least five from 2025 or 2026. Aim for 10 to 14 papers plus follow-up sources.
- You are read-only except for the two output files named below. Do not edit anything else.
- Tools: use WebFetch / WebSearch if you have them; otherwise load Exa via ToolSearch (`select:mcp__claude_ai_Exa__web_search_exa,mcp__claude_ai_Exa__web_fetch_exa`). First confirm you can open one page. If no tool can open pages, stop and reply only `no access: web fetch`.

## Outputs (write both)

1. `frontier/<letter>.tsv`: ledger rows, tab-separated, no header, single-line cells, columns:
   `id title year venue type url fetched quote proves does_not_prove bearing`
   - `id` uses your assigned range (e.g. L101, L102, ...).
   - `type` is one of `paper preprint engineering repo trace secondary`.
   - `bearing` names the seed it supports or threatens, e.g. `seed B2; threatens B1`. No tabs or newlines inside cells.
2. `frontier/<letter>.md`:
   - A **scale audit table**: one row per paper: id, paper, eval hardware (GPUs x nodes), largest model, workload realism, limitation/future-work quote (short), scale-sensitive effect left untested.
   - **Seeds** (3 to 5): each with id (`<letter>1`, ...), source kind (future work / limitation / small-scale eval), the precise unanswered question, why it is plausibly scale-sensitive or open, the follow-up searches you ran (list the queries), what later work you found and whether it already answers the seed, and the smallest hardware that still preserves the phenomenon.
   - **Coverage**: what you searched, what you could not open.

Reply with at most 10 lines: number of rows, the seeds in one line each, and any fetch failures.
