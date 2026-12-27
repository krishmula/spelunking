# Cost, power and provisioning screen, 2026-12-26

The strongest negative evidence in this screen concerns a metric tradeoff. In llm-d's GLM-5.3 benchmark on MI355X, a 256k context plus 30k new tokens yielded 31.8 versus 37.6 tokens/s/GPU for separate versus colocated serving. The p99 gap between output tokens fell from 316–322 ms to 71–73 ms [L401, figs. 6–7]. The gap includes interruptions from prefill, so it cannot stand in for step time. The separate setup served twice as many requests in the illustrated round and used a transfer that reads only missing blocks. Even within that setup, changing the transfer improved p99.9 while worsening p99 on this workload [L401, text preceding fig. 7]. The 66–92% throughput range spans workloads.

The earlier llm-d Llama Scout comparison on H200 found gains concentrated in the middle of the load sweep [L402, fig. 1]. InferenceX jointly changes parallelism and pool sizes [L405]. Neither comparison isolates separation at fixed parallelism. Modular reports a slowdown with little detail [L404]. I found no independent failed reproduction of DistServe in this screen. A loss on one metric, a tuning warning and a failed reproduction carry different evidentiary weight.

## What the comparisons price

- **Capacity.** OSplit optimizes throughput within a scale-up domain [L406]. During GLM-5.3 upgrades, llm-d recorded median drains of 98 seconds for prefill and 169 seconds for decode over about five weeks [L403]. A draining group continues existing streams. Its drain time alone cannot establish how many GPU-hours were idle.
- **Power.** A B200 Max-Q comparison reports 8.6% more tokens per joule alongside 5.2% higher mean latency [L407]. DualScale combines phase placement and frequency control [L408]. AFlex addresses the analogous choices for attention and FFN [L410]. The abstracts alone cannot establish facility energy per request meeting both TTFT and TPOT targets.
- **Cost and carbon.** GreenLLM varies carbon intensity and GPU lifetime [L409]. ThunderServe compares deployment plans at fixed price [L411]. The MoE network analysis varies topology and bandwidth [L412]. These last two are adjacent comparisons. Neither establishes a price for moving KV between phases.

## Search record

Screened titles and URLs in literature.tsv for power, energy, carbon, provisioning, cost, economics, reproductions and benchmarks. Opened arXiv abstracts for L406–L412 and 2611.02975, setting aside the latter as device pooling with less direct relevance. Searched the web with the following strings, then opened source pages for L401–L405.

- "disaggregated" prefill benchmark slower than colocated vllm throughput llm-d degradation
- "disaggregated" prefill decode when hurts performance reproduction benchmarks regression GPU serving
- site:modular.com "20-30%" "prefill" disaggregation benchmarks
- site:llm-d.ai/blog disaggregation prefill throughput benchmark results degradation
- "DistServe" "reproduce" replication benchmark prefill decode disaggregation negative throughput
- "disaggregation" "regression" disaggregated prefill compared colocated throughput vllm benchmark site:github.com/issues

Checked against ledger.tsv, including existing studies L104, L106, L116 and L140. This is a targeted screen of engineering reports and abstracts. All numbers are author reports. No paper methods audit, artifact reproduction or independent validation. ArXiv years use initial submission. Modular's handbook page has no confirmed year.
