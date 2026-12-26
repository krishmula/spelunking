# Pass 1 attack brief (R09)

You are running adversarial review pass 1 on some candidates from R09, a research-gap search across LLM inference engineering for a masters thesis. Working directory: /Users/krishna/dev/spelunking/research/R09-inference-landscape-gaps.

Read first:
- `constraints.md` (scope, hardware: 16 GB MacBook Air M5 plus one Colab GPU; multi-GPU unconfirmed; one-year thesis).
- `candidates.md`, only the cards assigned to you.
- `/Users/krishna/.claude/skills/research-gap-dossier/references/adversarial-checklist.md` (the ten attacks, outcomes, decision rules).
- Use `ledger.tsv` to look up cited ids (`awk -F'\t' '$1=="L805"' ledger.tsv`).

Your job: try to kill each assigned candidate. Run all ten attacks on each. Run real, fresh searches (at least 4 per candidate): the exact research question as a sentence, the mechanism and synonyms, the strongest simple baseline, 2025-2026 arXiv papers, and current vLLM / SGLang / TensorRT-LLM / Dynamo / llm-d / LMCache issues, PRs and RFCs. Also check the closest named threats in the card: open them and read what they actually evaluate. Search adjacent domains (databases, OS, HPC, CDNs, distributed systems) for the same primitive.

Rules:
- Only a page you opened counts. Record every source you open as a ledger row. `fetched` = 2026-12-02, `quote` = a short verbatim passage. Never write a title, venue, or year you did not see. A failed fetch is `unverified` with an empty quote and supports nothing.
- Never resolve an attack from memory.
- Write only your two output files.
- Tools: WebFetch / WebSearch if present; otherwise ToolSearch `select:mcp__claude_ai_Exa__web_search_exa,mcp__claude_ai_Exa__web_fetch_exa`. If no tool opens pages, reply only `no access: web fetch`.

Outputs:
1. `pass1/<group>.tsv`: ledger rows, no header, 11 tab-separated single-line columns `id title year venue type url fetched quote proves does_not_prove bearing`, ids in your assigned range. `type` is one of `paper preprint engineering repo trace secondary`.
2. `pass1/<group>.md`: per candidate:
   - **Attacks:** ten lines, `N. Attack: Survives | Kills | Narrows | Open - reason [L<id>...]`.
   - **Queries:** the searches you ran.
   - **Verdict:** survives as is / narrow to <new question> / kill, and the one-sentence reason.
   - **Oracle or upside estimate:** the best number you can find or compute, labeled as estimate.

Reply in at most 8 lines: rows written, and one verdict line per candidate.
