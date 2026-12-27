# R18 · Distributed LLM inference and parallelism

**No thesis commitment yet.** Two questions warrant a screen. Thirteen claims already have close answers. No experiment ran. This is a separate T-08 investigation from [R17](../R17-distributed-parallelism/README.md). Its stronger switching-bound candidate remains worth comparing before selecting a project.

## Results at a glance

- **Where scaling stops.** In [L208] Tables 6–8, for a 128k prompt, batch 1, TP16 beats TP32 on step time (39.52 vs 47.30 ms). At 32 GPUs, CP4 with TP8 instead cuts TTFT to 10.95 seconds but raises step time to 71.31 ms. The [comparison tables](frontier/comparisons.md) show how two different numbers in the same paper move the estimated 16-GPU crossover to 327–429 additional tokens.
- **When replicas win.** Fit first. If full copies fit, independent requests can fill them and history is balanced, avoiding collective communication can win. If replicated weights displace KV or cause queues, the admitted request can be faster yet the service slower [L209][L129]. Compare equal logical capacity before allowing extra admissions.
- **How much each cause costs.** The [synthesis](synthesis.md) separates measured durations, modeled limits and counterfactual savings. A rank waiting inside an all-reduce can be paying for a slow producer. Treating that as both communication and imbalance double counts it.

## Recommendations

|Decision|Pick|Reason to stop|
|---|---|---|
|Overall thesis|No winner|Neither question has demonstrated material upside over a tuned simple baseline.|
|Currently available hardware|C1 local screening only|Public 16-token blocks can bound lost reuse but cannot establish GPU time.|
|Measurement study|C1, first priority|Drop the selector if simple rounded counts and legal smaller pages recover the decision.|
|Larger hardware|C2, second priority|Require multiple surviving nodes, complete independent backups and a measurable exposed transfer.|
|High risk, high reward|C2, conditional on an outage objective|Rapid CPU-backed recovery may leave too little to save. No average throughput case established.|

## Navigate the record

|Start here|Contents|
|---|---|
|[Landscape](landscape.md) · [Reading order](reading.md)|Taxonomy, timeline, deployment choices, limits and learning questions|
|[Layout](frontier/layouts.md) · [Architecture](frontier/arch.md) · [Communication](frontier/net.md)|Independent investigations and searches|
|[Literature](literature.tsv) · [Evidence](ledger.tsv) · [Other sources](other-sources.tsv)|1,330 catalog identities, 402 screened at least by title, 167 opened papers, 62 other sources|
|[Evaluation matrix](matrix.tsv) · [Limitations](limitations.tsv) · [R17 and R18 index](review-index.tsv)|39 substantive reviews here, 220 distinct paper entries across both detailed matrices. Earlier evidence is separately attributed.|
|[Candidate inventory and rejections](candidates.md) · [Panel](pass2/review.md)|Both reviews, attacks, shortlist and independent ratings|
|[Dossier](dossier.md) · [Proposals](proposals.md)|C1 explanation, C1 and C2 designs, gates, controls and access|
|[Coverage](coverage.md) · [Constraints](constraints.md) · [Prior work](prior.md) · [Decisions](decisions.tsv)|Counting rules, exclusions, uncertainty and decision trail|

L numbers resolve in [the ledger](ledger.tsv). Branch-local duplicate IDs map through [aliases](aliases.tsv). No claim of exhaustive coverage or priority.
