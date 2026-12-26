# Frontier sweep brief (R09)

You are one of fourteen parallel sweeps for a research-gap search across the whole of LLM inference engineering (topic T-05). The goal is a masters-thesis direction. Your job is evidence collection, not ideation. Your area is given in your task message; stay inside it.

Working directory: /Users/krishna/dev/spelunking/research/R09-inference-landscape-gaps

## What to extract

For each paper in your area, open the paper itself (prefer `arxiv.org/html/<id>`, `arxiv.org/abs/<id>` then the PDF; conference pages are fine) and record:

1. **Eval scale.** GPU model, number of GPUs, number of nodes, interconnect, largest model, whether workloads are real production traces or synthetic. Quote the evaluation-setup sentence.
2. **Stated limitations.** Verbatim, from the limitations / discussion / threats section.
3. **Stated future work.** Verbatim.
4. **Scale-sensitivity judgment.** Does the benefit plausibly change with more GPUs, nodes, tenants, models, larger models, newer hardware (H100/B200/GB200 NVL72, FP4), or real arrival patterns? If the evaluation was small (one GPU, one node, fewer than ~8 GPUs, toy models, synthetic arrivals only) and the benefit is scale-sensitive, say exactly which effect is untested and why it might shrink or grow.
5. **Follow-up check.** For the 3 most promising seeds, run at least two searches for later work (2025-2026 papers, vLLM / SGLang / TensorRT-LLM / Dynamo / llm-d issues, RFCs or PRs) that already did the named future work or the scaled evaluation. Open what you find and record it.

## Rules

- Only a page you opened counts. `fetched` = 2026-12-02 and `quote` = a short verbatim passage from that page. A search snippet is not a read. If a fetch fails, record `fetched` as `unverified` with an empty quote, and say so.
- Never write a title, author, venue, or year you have not seen on the source.
- Prefer papers from 2024 to 2026; include at least six from 2025 or 2026. Include the area's foundational paper(s) only when you extract a seed from them. Aim for 12 to 16 papers plus follow-up sources.
- Favor papers that state limitations or future work explicitly, and papers whose evaluation is small relative to how the mechanism would be deployed.
- You are read-only except for the two output files named below. Do not edit anything else.
- Tools: use WebFetch / WebSearch if you have them; otherwise load Exa via ToolSearch (`select:mcp__claude_ai_Exa__web_search_exa,mcp__claude_ai_Exa__web_fetch_exa`). First confirm you can open one page. If no tool can open pages, stop and reply only `no access: web fetch`.

## Outputs (write both)

1. `frontier/<letter>.tsv`: ledger rows, tab-separated, no header, single-line cells, exactly 11 columns:
   `id title year venue type url fetched quote proves does_not_prove bearing`
   - `id` uses your assigned range (sweep A: L101, L102, ...; sweep B: L201, ...; and so on).
   - `type` is one of `paper preprint engineering repo trace secondary`.
   - `bearing` names the seed it supports or threatens, e.g. `seed B2; threatens B1`. No tabs or newlines inside cells.
2. `frontier/<letter>.md`:
   - A **scale audit table**: one row per paper: ledger id, paper, eval hardware (GPUs x nodes), largest model, workload realism, limitation/future-work quote (short), scale-sensitive effect left untested.
   - **Seeds** (3 to 6): each with id (`<letter>1`, ...), source kind (future work / limitation / small-scale eval), the precise unanswered question, why it is plausibly scale-sensitive or open, the follow-up searches you ran (list the queries), what later work you found (cite ledger ids as [L<n>]) and whether it already answers the seed, and the smallest hardware that still preserves the phenomenon.
   - **Coverage**: what you searched, what you could not open.

Reply with at most 10 lines: number of rows, the seeds in one line each, and any fetch failures.
