# What earlier systems already solve

Local H numbers refer to [history.tsv](history.tsv). These are selected passage and abstract screens. No performance result transfers from these systems by assumption.

## How the unit of work changed

The [Berkeley report](https://www2.eecs.berkeley.edu/Pubs/TechRpts/2008/Archive/EECS-2008-134.pdf) (H11) makes the byte denominator crucial. Count traffic **after** cache filtering. For fixed work F and actual DRAM bytes B, elapsed time is at least max(F/peak arithmetic rate, B/peak bandwidth). This ideal lower bound permits perfect overlap. F must count operations in the format actually executed. Quantization may introduce unpack work and padding may add useless operations. At small batch, dependent loads or too few independent tiles may also prevent reaching either limit. H19 distinguishes warp residency from useful performance. Increasing occupancy by shrinking tiles can increase traffic. The resulting throughput loss is compatible with a higher occupancy counter.

H9 Clipper already combined caching and batching in 2017. H10 Clockwork asks how much predictability can be preserved when composing individual DNN inferences into a service. H1 Orca changes the scheduling unit to one model advance, letting requests leave or enter before the whole batch completes. The price is that the next shape depends on who finished, which prefixes survived and which arrivals the previous step delayed. H12 Vidur makes a large search over these decisions affordable through component profiling. Its abstract reports under 9% latency error in its evaluated range. This does not bound the error in the *difference* between two policies near an admission threshold. Validate the ranking, late-token rate and queue slope on real hardware at each proposed crossover.

## Transfer tests

|Prior result or primitive|What can transfer|Broken assumption and required control|
|---|---|---|
|Eddies H13, adaptive query order at legal boundaries|Choose among runnable prompt fragments when a previous tile completes|Layers depend on prior outputs. Reorder independent requests only. Compare the same legal set with an exhaustive table lookup before crediting a controller.|
|IX H7, bounded packet batches|Cap work before yielding the device to an urgent decode|Equal token counts have different execution costs. Compare with a measured time budget and fixed aligned chunks.|
|Frosting H15, application-level SLOs in shared storage|Propagate request urgency to KV reads|Storage completion is useful only if admission and consumption follow. Charge stale reads, evictions and recomputation to the request.|
|Breakwater H2 and Homa H14, receiver credit and controlled overcommitment|Throttle the producer before it strands scarce resources|A credit for an RPC or packet says little about how many distinct source pages remain pinned. Compare count, token, physical byte and measured queue-delay limits. If they rank requests identically, byte accounting adds little.|
|Loom H20, NIC enforcement|Move per-flow priorities out of the host path|The NIC may finish transmission before all readers acknowledge safe page reuse. Split fabric service time from the wait for the last reader.|
|Arachne H4, Shenango H3 and Caladan H6, core ownership and rapid reallocation|Protect launch threads while lending CPU to experts|Issued CPU matrix work cannot always yield instantly. Core affinity leaves shared memory channels exposed. Compare dedicated cores, memory placement, bounded lending and a no-lending control.|
|Gandiva H5 and Gavel H8, repetition and heterogeneous placement|Learn phase-specific device rates and move work at coarse boundaries|Expert skew and changing context break stationarity. Charge weight warmup, KV migration and the slowest rank, then test on a load shift.|
|Network disaggregation H17, production hotspots H18 and HydraServe H16|Use placement to reduce simultaneous transfers through hot links|Bandwidth-rich isolated pairs can share a bottleneck at a switch. Compare placements on the same topology and offered traffic. Cold model loading and synchronous decode have different deadline tolerance.|

## Revival and negative controls

Recurring ideas have evidence of renewed applicability, but the searches do not establish abandonment. Receiver credits make sense again when a producer pins large remote-readable allocations, even with a fast fabric. Core lending deserves reconsideration when quantized experts fit in host memory and bursty dispatch leaves uneven CPU demand. Both already have mature precedents. A contribution needs a measurable coupling to page lifetime or rank synchronization after tuning those precedents. A result that a static reserve matches lending, or a count limit matches byte credits, would materially limit the case for a new mechanism.

## Discovery boundaries

Searches included Orca OSDI, Breakwater queue overload credits, Shenango and Arachne, Berkeley roofline operational intensity, Vidur simulation, SIGMOD adaptive Eddies, SIGCOMM Homa priorities, NIC scheduling and datacenter hotspots, HotCloud storage SLOs, serverless cold starts and CUDA occupancy. Followed venue pages to abstracts, author PDFs and the CUDA guide. Used the Berkeley course mirror for Eddies after a certificate error on the database group server. The PDF text did not establish a reliable publication date. Separate unconfirmed leads included a historical GTC talk and a DRF listing with bibliographic information only. Coverage is selective, especially for real-time theory, memory-controller arbitration, and database buffer management.
