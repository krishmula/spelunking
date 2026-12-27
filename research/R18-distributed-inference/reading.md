# Reading order

Use [the evidence ledger](ledger.tsv) for links and [the matrix](matrix.tsv) for setups, sections and controls. This sequence builds skills rather than ranking papers by citation count.

1. **Draw a decode step.** Read the survey [L11], then Efficiently Scaling Transformer Inference [L120], MQA [L201], GQA [L202] and DeepSeek-V2 [L203]. Draw one layer at TP2 and TP8. Mark where the number of KV heads stops further sharding.
2. **Draw the queues.** Compare Sarathi-Serve [L90], DistServe [L30], Mooncake [L92] and EvoDP [L40] Table 4. Explain how more hits and worse service can coexist. Add request deadlines from [L31] and fairness from [L91].
3. **Calculate a crossover.** Read [L208] Tables 6–8 with [the comparison note](frontier/comparisons.md). Contrast TKNP [L209] Figs 8–9 and [L129] Figs 2, 8 and 9. Label each improvement as fit, active service or queue relief, allowing more than one.
4. **Identify actual dependencies.** Read the collective survey [L132], [L302] §VI, [L345] §5.2.1, [L315] Fig 15 and [L341] App G. Inspect [L337]. Explain why aggregate communication duration can exceed recoverable wall time.
5. **Change the mesh.** Start with Alpa [L87] and AlpaServe [L86]. Compare Helix [L111], ReMP [L103], PipeLive [L133], SPLASH [L101] App G and Amoeba [L143]. List the largest simultaneous source and destination allocations during a switch.
6. **Change the model.** Read DeepSeek-V3 [L204], [L222] §4.2 and [L239]. Contrast sparse heads [L213], speculative resampling [L228] and modality scheduling [L238]. Identify optimizations that change the work or outputs.
7. **Challenge C1.** Read [L69], [L61], [L74], [L44] §2.2, [L411] §4.4 and [L48] Table 3. Inspect [L66]. Explain why matching at 16 tokens can be sufficient even without raw tokens, and why that does not predict latency.
8. **Challenge C2.** Start with [L71] and [L80]. Read [L2] §6, [L1] §3.1 and Fig 10, [L3] §5.3, [L60] Fig 20 and [L415]. Draw a node outage that removes both the primary expert and its only backup.
9. **Before a thesis decision**, compare the [prior shortlist](../R17-distributed-parallelism/proposals.md), [reviewers](pass2/review.md) and [stopping criteria](proposals.md). A persistent doubt is whether either narrow signal remains material after the strongest inexpensive fix.
