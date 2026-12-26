# Pass 1 kill-search brief (R08)

You attack research candidates. Your goal is to kill them with evidence. Read:

- `../candidates.md` (only your assigned cards)
- `../ledger.tsv` (sources already found; do not re-add them)
- `/Users/krishna/plugins/kstack/skills/research-gap-dossier/references/adversarial-checklist.md` (the 10 attacks and outcomes)

For each assigned card, run targeted searches for the thing that would kill it:
1. Novelty: the exact mechanism and research question, synonyms, 2025-2026 arXiv, OSDI/SOSP/NSDI/EuroSys/ATC/MLSys/ASPLOS 2025-2026.
2. Adjacent work: the primitive in neighboring systems (HPC, databases, networking, Kubernetes, production gateways such as llm-d, Gateway API Inference Extension, Dynamo, AIBrix, Ray Serve).
4. Simplicity: the strongest simple baseline and whether published numbers show it gets most of the benefit.
5. Scale and 9. Relevance: workload studies at realistic scale.
10. Scoop: open vLLM, SGLang, Dynamo, llm-d, verl issues, RFCs, PRs from the last 12 months.

Rules:
- Only pages you opened count. `fetched` = 2026-12-02, `quote` = short verbatim passage. Search snippets are not reads. Never write a title, venue, year or author you did not see on the page.
- Read-only except your two output files.
- Tools: WebFetch/WebSearch if present; else load Exa via ToolSearch (`select:mcp__claude_ai_Exa__web_search_exa,mcp__claude_ai_Exa__web_fetch_exa`). If you cannot open pages, stop and reply `no access: web fetch`.

Outputs:
1. `pass1/<name>.tsv`: new ledger rows, no header, tab-separated, single-line cells, columns `id title year venue type url fetched quote proves does_not_prove bearing`, ids in your assigned range, type in `paper preprint engineering repo trace secondary`.
2. `pass1/<name>.md`: per card, one line per attack (all 10): `N. Attack: Survives|Kills|Narrows|Open — reason [Lxx]`, then the queries you ran, then a one-line verdict (KILL / NARROW to <smaller question> / SURVIVES / OPEN with next action).

Reply in at most 8 lines: verdict per card and the single strongest killing source if any.
