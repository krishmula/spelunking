# R17 landscape: distributed LLM inference and parallelism

As of 2026-12-26. Source ids such as [L56] resolve in [ledger.tsv](ledger.tsv). Numbers are the source's own unless marked (calc). "Unmeasured" means our search did not find a measurement. See [coverage.md](coverage.md) for what the search missed.

## The short version

1. Adding GPUs to one model copy buys three different things: memory for weights and KV cache, memory bandwidth, and compute. Papers usually report the sum.
2. Tensor parallelism (TP) for small-batch decode stops paying early. An 8B model gains 1.9x from 8 GPUs [L56]. A 70B int4 model gains 6% going from 4 to 8 [L166].
3. The reasons given for that loss disagree: collective barriers [L56], host CPU and sampling work [L87], slowest-GPU wait [L58], coordination between shards [L520], or lost KV room [L88]. The closest to a full diagnosis is [L588], on one eight-GPU node, and it does not add up to an end-to-end breakdown.
4. The preferred layout differs by phase. Prefill favours pipeline (PP) or context (CP) splits. Small-batch decode favours TP. Large-batch MoE decode favours expert parallelism (EP) with DP attention.
5. For MoE models the 2026 frontier has moved from "make EP work" to skew, rank failure, and changing EP width while serving.
6. Planners report absolute error, not whether they pick the right layout.

## 1. The strategies

| Strategy | What is split | Traffic per layer | Main limit | Where it wins | Status |
|---|---|---|---|---|---|
| TP (1D) | Weight matrices and heads | Two all-reduces [L402] | Barrier latency at small batch; KV duplication past the KV-head count [L400] | Decode latency within one fast node [L257] | Mature |
| 2D, 2.5D, 3D TP | Weight matrices on a grid, with copies | Smaller groups, less volume | Extra weight copies; no decode test found [L418][L419] | TPU slices [L396] | Dropped on GPUs |
| PP | Layers | One activation hop per stage | Bubbles; host sync; weights re-read per micro-batch [L9] | Prefill, slow links, high load [L248][L258] | Mature, engines being repaired [L261][L250] |
| DP replicas | Requests | None | Weight copies reduce KV room; cache fragments | Throughput when the model fits [L381] | Mature |
| DP attention with EP | Requests for attention, experts for FFN | Two all-to-alls | Lockstep with the slowest rank; skew; blast radius | MoE decode at large batch [L215][L129] | Mature |
| Sequence split (Ulysses) | Tokens, then heads | Two all-to-alls [L404] | Head count | Prefill, DiT | Mature |
| Context split (ring, Star, APB) | Tokens and KV | Ring passes or none | Approximate variants lose multi-hop accuracy [L397][L398] | Very long prefill [L132] | Contested |
| Sequence-sharded decode (KVP, DCP, Helix) | KV across ranks, one query | One merge | Feature breakage; MLA first [L259][L138][L70] | 128K and longer | Emerging |
| Attention and FFN on separate GPUs (AFD) | Layer halves | Activations each layer | GPUs held for experts | At most 1.17x on NVL72 at 4K to 16K context [L141], 1.9x on older clusters [L133]. Modelled with mixed GPUs, 0.48x to 1.82x by budget and target [L664] | Contested |
| Weight fetch instead of token shipping (DWDP) | Experts by remote read | Asynchronous reads | TTFT rises; prefill only [L220] | Skewed prefill on NVL72 | Emerging |
| Vocabulary split | Embedding, LM head | One gather and sampling | Unmeasured in decode; sampling is covered by [L87] | Large vocabularies | Neglected |

## 2. Where scaling stops

| Setting | GPUs | Result | Source |
|---|---|---|---|
| 8B FP8, batch 1, H200 megakernel | 1 to 8 | 2.73 to 1.43 ms TPOT; all-reduce is 30% of time at TP8 | [L56] |
| 8B int4, 8 H800 | 1 to 8 | Best at 2 GPUs (3.46 ms), 3.78 ms at 8 | [L166] |
| 70B int4, 8 H800 | 1/2/4/8 | 24.78, 15.90, 11.86, 11.22 ms | [L166] |
| 70B, A100, multi-node | 4 to 128 | Flat or rising after 16 | [L55] |
| 3B, TP8 over two nodes | 4 to 8 | 0.86 to 11.56 ms TPOT, with vLLM's custom all-reduce off | [L270] |
| 14B reasoning, 4 GH200 | 1 to 4 | 1.7x; a 1.5B model gets slower | [L168] |
| 13 models, 2 GPUs | 1 to 2 | Median 1.59x peak throughput with TP over RDMA; replicas win on 11 of 13 at batch 64 | [L341] |
| 32B reasoning, 8 H200 | 1 to 8 | TP8 6.15x, DP8 4.9x, four TP2 replicas best | [L88] |
| MoE EP width, one GB200 rack | up to 64 | Throughput peaks at EP16 to EP32 | [L141] |
| Dense model on a 72-GPU domain | 8 to 72 | Unmeasured in public sources found | |

Distance from the weight-read floor grows with TP. For the 8B case the floor is 1.7 ms at TP1 and 0.21 ms at TP8 (calc, 8 GB of weights at 4.8 TB/s). Measured step times are 1.6x and 6.9x above it.

## 3. What costs the time

**Communication.** Small-batch decode all-reduces carry 4 to 8 KB at batch 1 and 128 KB for a 70B at batch 8 [L56][L55]. They are latency-bound: barriers are 32 to 62% of a small all-reduce [L56], and a decode all-reduce uses about a quarter of NVLink bandwidth [L257]. Reported decode shares are 11.4% [L422], 30% [L56] and 38% [L50], with different models, batches and kernels. Prefill is bandwidth-bound, at 9 to 23% [L51].

**Host work.** Non-scalable work is about 41% of an iteration for a 32B model at TP4 [L87]. Too few CPU cores raise TTFT 1.5 to 7x [L337]. Google reports TPU gaps of 15.7 to 20.4 ms per batch change, 60% of decode idle [L137].

**Waiting for the slowest rank.** In dense TP, about 40% of communication time, measured in fine-tuning only [L58]. In MoE prefill, a 20% spread in sequence length costs about 12% [L220]. Layer time rises as 513 + 1051 R microseconds, where R is the busiest rank's load over the mean, and R grows from 1.20 at EP4 to 2.24 at EP24 [L225].

**Pipeline bubbles.** Four stages idle 43% with 4 work units and 16% with 16 (calc from the formula in [L257]). Imbalanced last stages add 22 to 40% [L250]. Engine gaps add 12 to 19% per stage start [L250]. Fixing engine gaps alone gave 1.24x to 3.17x [L261].

**Idle DP ranks.** A dummy pass takes as long as the busiest rank's step: 27.8 ms while a peer runs a long prefill, against 2.7 ms with no load [L636]. An idle rank still holds experts, so it cannot leave while peers run. With even routing, partial idling is at most 1.45% of GPU time at two requests per rank (calc, see `pass1/R2.md`).

## 4. Reducing communication

| Approach | Works | Does not |
|---|---|---|
| Faster small collectives | In one NVLink domain, 4 to 5 microseconds [L56][L57]; across nodes on one platform [L55] | Vanilla megakernels regress up to 10x on 8 nodes [L79] until fence handling is fixed |
| Overlap | Prefill [L51]; MoE at more than 64 to 128 tokens per device [L215] | Decode: 1.01 to 1.05x [L51]; turned off on NVL72 [L142] |
| Compression | PCIe, 1.8 to 2.1x TTFT [L53]; NVLink prefill, 1.16x [L54] | NVLink with plain block formats, 0.56 to 0.70x [L53] |
| Skipping syncs | Layers retrained for it [L50][L74] | Without retraining, only one method found, on older models [L59] |
| Replicating weights | Hot experts [L212][L217] | Dense 2.5D is untested in decode |

## 5. Choosing and changing the layout

Seen-configuration error is 5 to 9% [L365][L370][L363]. It grows to 13 to 16% on unseen GPUs [L363] and 25% on two nodes [L291]. Independent tests report 17 to 619% across simulators [L363]. Error and ranking quality are different: a simple bandwidth model had 29.6% error but ranked GPUs better (tau 0.88) than a learned model with 8.5% error (0.78) [L371]. For layouts, [L686] ranks from short runs inside one node, and projects two-node pipelines at 11.6% median error. We found no ranking check where TP or expert parallelism crosses nodes.

Layouts can now change in place inside a node: 215 to 434 ms for TP to EP [L3], and under a millisecond of transform time for TP merges [L546]. Elastic EP takes 4 to 13 s [L1], or 0.82 s of downtime after 92 s of preparation [L23]. When to switch is left open by the mechanism papers [L103][L10]. On 8 GPUs, switching widths added 18.9% goodput over the same scheduler with fixed widths [L723]. Routing among fixed widths, with no switching, beat a tuned fixed setup by 1.82x on average [L627]. The strongest trace result uses a fixed threshold [L379].

## 6. MoE at scale

- **Skew.** Token-balanced placement (EPLB) gives 2.54x decode at large batch [L215] but lowers throughput 10% [L218] or 4.6% [L216] at small batch, where the number of distinct experts read matters more than tokens. Replicas cost 19 to 75% of KV room [L212].
- **Drift.** The set of hot experts overlaps 87% one step later and about half after 500 steps [L216].
- **Failure.** One lost rank stops the group. Repair takes 6 to 11 s with elastic EP [L24][L22], against minutes for a restart; in-flight requests fail and retry [L22]. Slow but alive ranks are out of scope in every repair paper opened. Steady speed differences between GPUs are covered by placement [L351][L227], and one system removes the barrier itself [L646].

## 7. Model architecture

- MQA and GQA cap useful TP at the KV-head count. MLA has one latent, so TP duplicates it. Replacements exist [L85][L400][L415][L414].
- Hybrid linear-attention models keep fixed-size state in most layers. TP for state-space layers is measured to 4 GPUs and 1,024 tokens [L195]. Uniform layouts across unlike layers are the engine default. Splitting stages by operator, with a layout for each, serves hybrid models up to 1.78x cheaper than the best feasible rival on H100 [L109].
- Speculative decoding inside TP leaves ranks idle while drafting. Splitting GPUs between draft and target gives 1.43x at batch 1 [L166]. PP with speculation was blocked or broken in the main engines [L282][L276][L277][L330]. vLLM fixed it between September and November 2026 [L641][L643][L642].
- Lower precision shrinks weights but not activations. The change in communication share from BF16 to FP8 to FP4 on one model is unmeasured.
- Vision encoders lose from TP; running them as data parallel is now an engine flag.

## 8. Slow links and unequal devices

- PP tolerates bandwidth down to about 50 Mbps but pays one round trip per stage per token [L89].
- TP needs fast collectives. RDMA over Thunderbolt or Ethernet makes TP win at two nodes [L106][L341]; Wi-Fi all-reduces take about 150 ms [L89]. Beyond two nodes the only numbers are a vendor's [L123].
- On eight PCIe consumer GPUs, EP spends 81.6% of time communicating, and host-memory routing recovers most of the gap to NVLink [L232].
- Unequal GPUs need equal stage times, not equal memory. The gap between the two rules reached 31x [L89]. Using fewer devices can win.
- Node loss in unequal pipelines is supported [L98][L91], but its cost under load is unmeasured.

## 9. Serving around the layout

- Prefix-aware routing gives large TTFT gains when replicas are independent [L511]. When ranks step together, it raised p99 TTFT 66% [L392].
- Different TP degrees for prefill and decode are supported, but the only benchmark found uses equal degrees [L487].
- GPU stranding for 4, 8 and 16 GPU instances has no LLM-specific public figure.
- KV memory stranded between replicas has one: 7.9% of cluster memory in a busy period with load-aware dispatch, 0.7% with request migration [L7]. Migration also cut P99 TTFT from 18.05 to 5.23 s in one overload test [L710].
- Traffic classes share links. Over two nodes, KV writes lengthened expert-parallel decode steps by 12.2% with 16 MiB batches and 0.3% with 2 MiB in flight [L677]. Fixed 256 MiB chunks gave 2.3 to 4.1x higher p99 all-reduce than deadline-aware pacing inside a rack [L431]. Across nodes, congestion control for the mix exists in simulation only [L665].

## 10. What production runs

| Operator | Prefill | Decode | Source |
|---|---|---|---|
| Huawei CloudMatrix | EP32 on 16 NPUs | EP320 on 160 NPUs | [L129] |
| Meta, 70B online | PP4 with TP2 | TP8 | [L134] |
| Google Ironwood, GLM-5.3-Flash | PP8 | TP8 with 8-way DCP | [L137] |
| SGLang on GB200, DeepSeek | 2 to 4 ranks | EP48 | [L143] |
| SemiAnalysis sweep, GB200 | TP4 | EP4 to EP32 by load | [L136] |
| AMD MI300X | DP8 with EP8 or EP16 | EP16 groups to limit blast radius | [L140][L151] |

## 11. Status of directions

- **Mature:** 1D TP, chunked prefill, prefill and decode disaggregation, wide EP, redundant experts.
- **Moving fast (months):** MoE fused kernels, expert balancing, elastic EP, layout planners, TP determinism.
- **Neglected:** scaling-loss attribution, capacity separated from speed, ranking accuracy across nodes, ranks that slow down mid-service.
- **Dropped, and why:** 2D and 2.5D TP (no stated reason; our reading is that cheap NVLink removed the need); AFD on uniform racks (small gain); two-batch overlap on NVL72 (latency already low); ring decode (padding and step time [L132]); compiler auto-parallelism inside engines (kernels still need hand work [L553]).
