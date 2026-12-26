# Reading order and questions to carry forward

1. **Define the outcome.** [L6005] and [L6001] Table 5. Reconstruct cost per verified success when failed attempts consume budget. Why is a zero-success cell undefined?
2. **Understand search.** [L1003] → [L1006] → [L1008] → [L1013]. Draw serial revision, best-of-N and a search tree. Mark which branches must finish and which merely inform a choice.
3. **Study stopping.** [L1027] → [L1028] Algorithm 2 → [L7001] p7 → [L7002] p6 → [L1043]. Separate a change in generated text, vote membership and reducer. Determine whether identical start time is sufficient under preemption.
4. **Read workloads before policies.** [L1] → [L3] Fig 14 → [L4] Table 3 → [L18]. Identify which timestamps are client-side and which events the release can actually reveal.
5. **Follow a suspended request.** [L3017] → [L2008] Fig 12 → [L2023] Fig 9 → [L2034] Fig 4 → [L4002]. Work through pinning a shared prefix while another root waits for memory.
6. **Follow a task through two queues.** [L3001] → [L3006] Table 2 → [L7011] p4 → [L7108]. Ask whether the tool wait is a service demand or a symptom of contention.
7. **Learn the evaluation argument.** [L6] Fig 3 → [L9] → [L7009] p4 → [L7008] pp4–9 → [L7104]. Explain why deterministic timing can still choose the wrong cap and why a poor timing estimate can choose correctly.
8. **Check effects and failure.** [L5001] → [L5009] → [L5013] → [L20] → [L4022–L4026]. Identify what survives a timeout and when an external action can be safely retried.

Open doubts for discussion, not evidence: Can a complete uncancelled bank be linked to realistic progress traces? Does the serving stack actually split branches? Do tool timeouts trigger retries often enough to move a cap? Can an isolated test suite reproduce its outcomes after resource changes? Would a cheap live sample be sufficient?
