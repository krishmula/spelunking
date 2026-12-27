# Relation to earlier records

Read by the lead after discovery finished and after the gap-class subagents had started. Discovery and gap subagents did not see this file.

| Earlier card | What it found | Bearing on R17 |
|---|---|---|
| R08-C2 and C2' | No source found then that measures per-rank skew when best-effort work shares a tensor-parallel instance. Two simple baselines left it Open. | R17 asks about skew without co-located work, the control R08-C2' would need. |
| R08-C3 and C3' | KV transfer contention mostly answered by topology-aware pairing and live signals. | Any mixed-traffic candidate must differ from these. |
| R08-C6 | Pipeline bubble filling killed. Interleaved bubbles measured at 3.2 to 10.6%. | A bubble-filling mechanism stays killed. Attribution alone does not reopen it. |
| R08-C7 | Hardware counters logged at TP 1, 2, 4. | A possible method source, not an answer about loss. |
| R09-C1 | In-flight KV through instance failure. | Overlaps rank-failure ideas. Whole instances there, one rank here. |
| R09-C7, C12 | Batch invariance and speculation under expert parallelism. | Reopen only with new evidence. |
| R09-C9 | Megakernel gains at TP above 1 under load. | Overlaps loss attribution. New since then: SiFAR and GB200 kernel papers. |
| R10-C15 | Parked: restoring a live request after the tensor-parallel degree changes. Needed a real topology-change trace and a bound against replay. | R17 has newer switching work to check against. |
| R13-C3 | Expert skew making another rank wait on host launch. Killed or low. | Stay clear of the launch-dependency framing. |
| R15 (in progress elsewhere) | Disaggregation. | R17 leaves transfer, leases and pool splits to R15. |
| E00, E01 | Batch 8 step time unexplained on the M5. | Same attribution problem on one device. Its method carries over, its numbers do not. |
| E07 | The best speculative depth flipped because one setting used a different attention kernel. | Any layout comparison must confirm the same kernels run at every GPU count. |
