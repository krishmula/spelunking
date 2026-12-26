# Reading order and open doubts

Use [catalog](catalog.tsv) for titles and URLs, [matrix](matrix.tsv) for conditions, and [ledger](ledger.tsv) for code and traces.

1. **Define the unit of work.** [L37] then Orca [L25], PagedAttention [L14] and the survey [L13]. Draw two calls finishing at different times. Which resources are released at each boundary?
2. **Trace a scheduling decision.** [L9] Figs 7–11, [L1] and [L402]. Follow a request from rank to fit to budget to launch. Why can being first fail to secure service?
3. **Change the objective.** [L104] Theorem 4.4, [L105] Table 7, [L107] Tables 3–4 and [L101] Table 2. Predict which tenant loses when optimizing mean completion instead of tail violations.
4. **Study imperfect information.** [L102] Fig 4, [L132] Appendix A and [L103] §8. Write down the information each oracle knows and which actions remain forbidden.
5. **Make delay concrete.** [L16], [L106] Eq 10, [L10] Table 2, [L114] Fig 14 and [L11] Fig 8. Compare waiting for a release, pausing execution and freeing memory.
6. **Move to a cluster.** [L303], [L310], [L314] Table 3, [L317], [L324] Fig 14, [L335] Appendix I. Account for where the queue moves and which metric changes.
7. **Replace calls with applications.** [L201], [L203] Table 3, [L204] Table 8, [L232] and [L206]. Identify tool waits that can overlap and which branches determine completion.
8. **Try to reject C1.** [L39] Fig 15, [L30] §4, [L205] appendices, [L40] App C and [L41]. Distinguish omitted edges from added barriers. Could a trace owner release predecessor IDs cheaply? Would the decision survive a simple bracket? These are doubts, not findings.
