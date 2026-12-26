# What survives the trip from fewer bytes to a better service?

**A smaller cache can help through three distinct routes.** More requests can fit, a decode step can move fewer bytes, or the service can restore a useful prefix sooner. A method can win on one route and lose on both others. A fourth consequence, changes to the generated answer, can dominate all three.

This is a cross-paper interpretation of the frontier matrices. Numbers are author reports. The bounds and example below are analytical aids. No new experiment ran. Ledger IDs link to the precise comparisons through the matrices. CacheBlend [L204], Preble [L207] and Penelope [L219] each count once.

## Follow the resource that becomes available

|Change|Where a saving can occur|Cost or constraint that survives|Useful comparison|
|---|---|---|---|
|MQA, GQA, latent KV [L101] [L102] [L103]|Fewer channels written and reread starting at prefill|Conversion quality, sharding, latent expansion, separate position data|Hold parallelism and batch size fixed first, then retune both. DeepSeek-V2 changes model and runtime together.|
|Factor or quantize [L104] [L105] [L106] [L107] [L120]|Narrower stored vectors or arithmetic in a smaller basis|Recent full-precision tail, scale and exception reads, reconstruction, workspace|Measure allocated pages and actual traffic separately. A format that fits under the cap can still take longer to read.|
|Sparse prefill, selective decode, irreversible eviction [L112] [L111] [L108]|Respectively fewer prompt interactions, fewer decode reads, fewer retained positions|Index creation, resident unselected KV, later dependencies on discarded history|Report prefill, step time and physical reclamation independently. Match *visible information* as well as token budgets.|
|Paged allocation, virtual mapping, packing [L1] [L2] [L5] [L6]|Avoid reserving maximum length, bypass indirection, or reclaim holes|Page mapping, alignment, partially live blocks, skew across heads|Hold live positions and kernel family constant where possible. Show the allocator can refill freed space with independent work.|
|Exact prefix and hybrid resumption [L301] [L7] [L10] [L19] [L20]|Skip prefill up to a valid boundary|A token match can lack a usable recurrent checkpoint. Locked or branch states can outlive the intended cap.|Log matched length, restorable length, restored length, replayed tokens and state slots separately.|
|Segment, semantic and cross-model reuse [L204] [L321] [L326]|Reuse beyond the first mismatch|Positional alignment cannot by itself restore changed causal inputs. A writer and receiver may differ.|Compare exact prefix, full prefill and repair at fixed receiver. Test fact reversals, changed instructions and different history orders.|
|CPU, SSD, remote placement [L206] [L215] [L216] [L217] [L221]|Hold a working set beyond HBM, avoid rebuilding expensive prefixes|Host writes, read amplification, control traffic stalled behind bulk DMA, queues|Charge insertion and unsuccessful lookups as well as hits. Compare recompute, host-only and asynchronous multi-tier paths.|
|Split phases, migrate or route [L203] [L205] [L207] [L218] [L220]|Reduce interference, rebalance queues, increase locality|Extra transfer, contention, hot replicas, stale load estimates|Compare against tuned colocated serving, sticky sessions and queue-aware routing at identical total resources and offered arrivals.|
|Speculate or branch [L316] [L317] [L318]|Avoid retaining every branch at maximum fidelity or overlap costly full-state reads with drafting|Rejected slots, verification traffic, full backup, changed kernel shape|Report peak across tiers, approved output per verification, time spent restoring branches, and equivalence under matched shapes.|

### Capacity bound

For uniform dense attention, define payload per token as the sum over layers of KV heads × (key width × key bytes + value width × value bytes). With equal element widths this gives the familiar factor of two. Use each layer's actual retained positions for sliding windows. For shared pages count physical copies once. For latent models count latent and positional components. For recurrence add checkpoints separately.

For each pool, a necessary fit condition is

    live physical pages × allocated page bytes
      + checkpoint bytes outside those pages
      + indices, scratch, inflight copies and reserved slack
      ≤ available memory after fixed allocations

Count disjoint categories at the same instant. A shared allocator can strand bytes *inside* a page. Separate pools can strand free slots on one side when the other is full. Neither allocator wins by definition [L13] [L14] [L20]. A hard cap on sequences, lack of waiting work, or a saturated compute stage can make freed slots worthless for throughput.

A concrete check comes from CoMixKV [L125] Table 8. Peak KV fell from 14.64 to 9.94 GiB, about 32%. Total peak fell from 79.26 to 74.43 GiB, about 6%. Wall time fell by about 27%. These three percentages answer different questions. Peak measurements alone cannot attribute the time saving to capacity.

### Critical-path bound

For fixed output and a fixed batch, let f be the fraction of baseline step time eliminated if the targeted work were free. If that work accelerates by r and exposed extra work costs e baseline steps, speedup is at most 1 / (1 − f + f/r + e), assuming unchanged other stages and no new overlap. Break-even requires e < f(1 − 1/r). For example, an assumed 10% share and a fourfold improvement leave only 7.5% of baseline time for exposed extra work. Queue relief and larger batches require a separate model. Kernel time summed across overlapping streams overstates f.

For retrieval, compare the avoided prefill service with the *incremental* critical path of lookup, transfer, unpack, repair and synchronization. Compute that path from dependencies, including startup and the final unhidden layer. Subtract queue time saved elsewhere only when directly observed. A first screen for tier admission is

    expected future usable hits × mean avoided service per usable hit
      > insertion cost + displaced work + extra load imposed on unrelated requests

Use conditional averages by object and load class. Reuse frequency, size and service saved are correlated. A high hit rate can coexist with negligible savings if most hits are short or cheap. Transfer time has a payload / effective bandwidth lower bound, but this alone cannot predict the tail of a contended queue. Partial early transfer can improve time to the second token while total bytes stay high [L211].

For the final comparison count original tasks completed correctly within the deadline per wall second at fixed resources. Include retries, failures, rejected arrivals and tool waits in the accounting. Report raw throughput, TTFT, TPOT, per-tenant tails, answer length and quality alongside it. Fixed-length replay isolates service cost. Free generation exposes changes in reasoning length [L128]. Closed-loop execution also allows retries and tool calls to alter the next arrival [L325]. Use all three before attributing a reversal.

## Apparent disagreements and discriminating comparisons

|Observations|Why both could hold|Comparison that could distinguish explanations|
|---|---|---|
|PagedAttention improves serving [L1]. vAttention improves on paged kernels [L2].|Replacing maximum reservations and removing kernel address indirection solve different costs.|Hold allocation pressure fixed, then vary mapping size and kernel. Repeat with short requests where tails waste more space.|
|KIVI reports 2.35–3.47× throughput [L104]. SAW-INT4 sees little change at short inputs and low load [L120]. Palu's high-quality group can slow a score kernel [L107].|The first allows larger batches. The second may have no queue to absorb headroom. The third pays reconstruction. Codecs and devices also differ.|Compare at common batch size, then maximum feasible batch, then equal deadline attainment under increasing arrival rate. Include a fused baseline.|
|SnapKV reports strong long-context retrieval [L110]. The visibility audit changes rankings [L115]. Instruction retention deteriorates selectively [L114].|A suffix containing the question supplies information unavailable when building a reusable document cache. Exact retrieval and following several instructions stress different dependencies.|Hide the question until after admission, verify tokenizer length and full-cache competence, then permute instruction order.|
|CacheBlend cuts TTFT [L204]. SAFE-KV chooses full prefill in its timing study [L306].|Selective overlapping repair and a stricter behavior-preserving suffix rule pay different costs. SAFE-KV times a resident single-request path. Cross-paper ratios cannot establish a revision of the same result.|Use the same receiver, edits, target fidelity and hardware. Cross resident vs fetched with isolated vs loaded service. Count full-prefill fallbacks.|
|LRU is competitive in trace simulation [L308]. Penelope lowers job time [L219].|Predicting the next hit and changing which spans can be evicted are distinct decisions. Preserving an expensive suffix changes the miss penalty itself.|Cross replacement order with legal eviction units. Report hit rate, avoided work and job time. The oracle must obey the same allowed operations.|
|KVStream helps under bursts but reports 0.81× under sparse reuse [L216]. FlatCake improves mean TTFT near saturation [L217].|A large enough reuse set can amortize queue management. Once host memory captures the useful set, extra storage work can be pure cost.|Sweep host fit, burst size, depth and insertion traffic independently. Keep offered arrivals fixed and include cold starts.|
|Prefix locality improves p99 [L207]. Reuse-first ordering can harm long requests [L313].|Placement across replicas and ordering within a queue affect different populations. A hot branch can gain while cold work waits.|Stratify by initial cacheability and tenant. Track oldest waiting request and fraction rejected alongside aggregate p99.|
|Output divergence occurs with prefix reuse [L22]. Variability also occurs without retained cross-request state [L13]. Shape changes alone alter floating-point outputs [L317].|Different paths, stored bytes, batch shape and stochastic execution can each change decisions. A score delta [L18] need not flip the winner.|Repeat identical paths first. At the same boundary and suffix shape, substitute state while holding attention KV fixed, then vary shape separately. Check first differing score, rank and final task outcome.|

## Interactions that a single component benchmark misses

1. **Precision × checkpoint spacing.** If an allocator grows attention blocks to meet a fixed recurrent page size, narrower elements can increase tokens per block. Under a simplified schedule with only one checkpoint every b tokens, a match of length m loses m modulo b tokens to replay. For a uniform remainder this averages (b−1)/2. Real branch points cluster, and internal checkpoints or independent pools invalidate the model [L15] [L19]. Reconstruct the actual valid position set before predicting any loss. Stale exported block size [L16] can produce a completely spurious result.
2. **Selection × layout × quality.** A head-specific policy [L113] can leave a union of many positions alive in one group. Packing [L5] [L6] or reading only selected pages [L111] helps different costs. Compare the same logical mask on both layouts. Then change the mask at fixed physical capacity. Vary whether page relevance metadata came from original or quantized keys. Either altered selection or changed arithmetic can explain quality loss.
3. **Agent editing × placement.** Truncating history can improve task success [L323] and simultaneously remove the prefix that made host restoration profitable [L325]. Order-sensitive document repair [L304] further changes the result. Hold prompt history fixed to measure transport, then let edits feed back. Separate reuse of a preexisting entry from recreation after eviction.
4. **Speculation × rollback × offload.** A lossy draft with full verification [L318] still needs a trustworthy accepted history. A deliberately retained aborted branch [L212] demonstrates the consequence of violating this invariant. It does not estimate deployed failure frequency. Compare restore from committed tokens with rewind, then add asynchronous movement. Track the version visible to the verifier.
5. **Failure × ownership × admission.** Renewing source retention [L235], failing a request [L233] and proving destination reuse safe are distinct actions. A separate fallback allocation [L234] can restore progress while old buffers remain pinned. Measure unavailable byte-seconds by peer and impact on unrelated work. Distinguish a live transfer from a lost completion signal. Neither a timeout nor lack of observed corruption [L230] proves safe release.
6. **Multimodal reuse × evidence selection.** Reconstructing a conditioned visual segment within rounding [L314] only helps if the selected frames contain the evidence. Oracle and model-driven selection diverge [L315]. Report evidence coverage, reconstruction error and answer quality separately, including downstream invalidation after middle edits.
7. **Isolation × fairness.** A sharing boundary [L312] determines which hits are legal. Admission debt [L311] determines who pays. Separate public and private prefixes before estimating either opportunity. Count physical bytes once and specify how benefits are attributed when several tenants reuse one block.

## Independent gap checks

These are tests for interpreting the literature. An open measurement does not automatically justify a new mechanism.

|Lens|Evidence and inference|What could close the question cheaply|
|---|---|---|
|A Explicit|[L203] p8 leaves coupled failure open. [L210] p12 assumes static topology. [L304] §6 separates retention from recreation. [L313] p11 calls for multi-step and cluster scope.|Check current recovery and scheduling paths before treating author future work as current.|
|B Scale|The shared fabric can become limiting even when pairwise transfers fit. [L218] uses packet simulation. [L203] includes real inter-node links.|Bound fan-in demand against measured link service. If below saturation with no synchronous bursts, a routing change has little headroom.|
|C Assumptions|Future questions, return times and locality affect [L115] [L307] [L325].|Mask future information and replay actual placement and idle intervals.|
|D Composition|A smaller payload can reduce recoverable prefix length under coupled pages [L14] [L15].|Enumerate legal boundaries for observed matches before benchmarking.|
|E Contradiction|The comparisons above differ in denominator, fidelity and operating point.|Repeat the baseline under both evaluation contracts before attributing a reversal to architecture.|
|F Generalization|[L319] p8 leaves non-LRU and non-full-attention cases open. Recurrence introduces checkpoint availability.|Compare predicted hits with restorable hits for the same trace.|
|G Production|Partial-hit writeback [L327], surviving bytes without routing metadata [L328] and missed asynchronous storage [L222] can each look like a policy miss.|Trace publish, discover, load and validate separately on pinned versions. Issue reports establish leads, not incidence or abandonment.|
|H Method|Kernel-only [L105], resident [L326], simulated [L218] and mean-only summaries [L121] answer narrower questions.|Count total service and deadline outcomes on the same offered workload. Include confidence intervals by session.|
|I Change|Reasoning length [L123] and branching [L316] change peak live state and future revisits.|Compare linear replay and real branching at equal generated token count and then equal solved tasks.|
|J Transfer|Memcache leases [L236] suppress duplicate fills. They cannot revoke an in-flight write. Persistent index recovery [L214] restores discoverability, which is only one step toward valid model continuation.|Separate permission to publish, access to memory and the semantic validity of restored state.|
|K Limits|[L116] conditions approximation on input structure. The capacity and critical-path bounds above constrain physical upside separately.|Give the proposed method free selection, perfect reuse prediction and zero codec time in separate bounds. Discard any target that still misses its required margin.|
|L Negative|Adapter losses in 12 of 18 pair-dataset tests [L326], sparse-reuse slowdown [L216] and chronological-order exceptions [L304] identify real failure regimes.|Include unchanged checkpoints, no reuse, and chronological order as controls. A selector must beat always falling back after paying its own cost.|

### How much evidence is missing?

The matrices contain many codecs, retention rules and transfer schemes. Several papers already jointly select techniques [L119] [L122] [L125] [L320]. Generic adaptive selection is crowded. The narrower comparisons here involve a different target variable, such as usable checkpoint positions, valid restored decisions or collateral loss during failure.

The evidence is thinner in this sample for energy per successful task, repeated failures with real transport completion, long interactive multimodal edits, and the cost of enforcing tenant boundaries under mixed public and private reuse. Device measurements, released production traces and full-stack comparisons are uneven. Missing fields are unknown, never proof of omission. An **evidence gap** needs a controlled comparison. A **capability gap** needs a pinned implementation that cannot meet a stated requirement. A **mechanism opportunity** also needs meaningful headroom against simple alternatives. Only the first follows from an incomplete comparison.
