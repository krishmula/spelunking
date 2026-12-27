# When does moving inference work pay?

**The strongest reason to split is a mismatch that persists after tuning the shared deployment.** A second pool can absorb a queue, free memory for a larger batch or run work on a cheaper device. Each benefit has a different expiry condition. A burst may end before capacity arrives. A larger batch can fill the link. A cheaper chip may require another whole replica. A useful result identifies which constraint changes the decision and how far the deployment lies from that change.

This reading connects the [phase](frontier/pd-matrix.tsv), [component](frontier/cuts-matrix.tsv), [memory](frontier/memory-matrix.tsv) and [operations](frontier/operations-matrix.tsv) evidence through the [ledger](ledger.tsv). Reported numbers belong to the cited studies. The arithmetic below illustrates bounds under stated assumptions. No experiments or independent reproductions enter this synthesis.

## A. Which explicit openings survive?

DistServe defers preemption and failure propagation [L102]. Checkpoint selection during reload [L32], surviving pipeline stages [L33] and partial expert recovery after a card failure [L39] already address parts of recovery. A narrower decision remains when a live peer stops making progress. Rerouting can restore service while the old peer still has permission to write. How much memory can safely return to admission before that permission ends? Recovery time after known loss answers a different question. The expert study explicitly leaves slow devices and partitions open [L39].

Similarly, Kairos identifies stale dispatch information and lost prefix locality [L107]. Crossflow already reserves capacity and rechecks the cache and request shape locally [L112]. A stronger question is how much of a reservation remains usable when a transfer slows between those checks. Compare against the existing recheck and pause policy before attributing value to extra prediction.

## B. What changes at scale?

Scaling by repeating independent units preserves local bottlenecks. DualPath reports proportional online scaling at 22 times the resources [L302]. Pooling across units changes the distribution of demand at each source. In Rivus, a four-node agent workload rarely exceeds source capacity. A separate 64-node simulation with skewed document demand finds 21.7% of windows oversubscribed, falling to 2.6% with selective replication [L318]. Workload and method change together. Those figures cannot identify a penalty per additional node.

A more discriminating comparison would hold aggregate demand per node fixed while varying how many destinations request the same prefix together. Replication buys egress at the price of space and writes [L320]. Splitting a read across sources also makes completion depend on the slowest required piece [L318]. Record the distribution of fan-in and the space displaced by replicas alongside aggregate bandwidth.

## C. Which assumptions carry the result?

Removing tool delays affects both the rate of requests and the time until cached state is reused. DualPath replays rounds without tool waits [L302]. The burst analysis in [L34] relies on predictable session growth and returns. At a fixed rate of new sessions, longer waits can increase the population of unfinished sessions. With a fixed population of clients, those same waits can reduce load. A claim about memory pressure needs the arrival rule and eviction policy.

Token counts in Azure traces [L46] cannot reconstruct shared prefixes. Mooncake exposes hashes at 512-token granularity [L47]. Two appends shorter than a block can therefore look identical to an analyst while differing in reusable work. This matters most when the alternative is a short local append to state already on the decoder [L113].

## D. Which combinations warrant attention?

|Combined decisions|Why their separate gains can disappear|Comparison that separates causes|
|---|---|---|
|Borrow decode capacity for prefill [L112] and route storage reads through decode [L302]|Both depend on spare capacity at the destination. A diverted read may occupy the fabric just as a borrowed slot needs state.|Enable each independently and together. Compare useful completions, queue time and reserved memory at the same load.|
|Use spare prefill memory for sparse decode [L311] and change roles in place [L108]|A nominally available device may hold state another device will soon need. Draining that state can delay the switch.|Hold the traffic change fixed. Compare warm switches with empty and occupied memory, counting remote stalls after the switch.|
|Pool experts [L202] and separate drafting from verification [L205]|Draft depth changes expert demand. Reassigning verification changes which device needs the state.|Retune expert width and split at each depth. Compare accepted output per allocated GPU and the longest service gap per request.|
|Recover network throughput [L31] and admit returning sessions [L34]|The link may recover while old transfers still occupy space needed by returning sessions.|Compare rate recovery, backlog clearance and recovery of session deadlines as separate events.|

These are hypotheses about shared resources. The cited systems use different platforms. Their reported gains cannot be multiplied.

## E. Why do apparently conflicting results coexist?

DistServe reports up to 7.4 times the sustainable rate per GPU against DeepSpeed-MII under a joint service target [L102]. Two colocated replicas lead on median TTFT for simultaneous arrivals in [L106]. Sarathi-Serve raises capacity under a token-gap constraint by chunking prefill [L103]. All three can hold if isolation protects active decodes at high load while an idle replica starts a new prompt sooner. A tuned pipeline also matters. In one replay, changing the default chunk policy to a tuned static choice raises attainment from 1.6% to 92.5% [L216]. A new scheduler needs that control.

The expert case offers a within-study check. FastAFD's 1.30–2.36× advantage over fixed expert parallelism of width four becomes 0.99–1.17× against the best width per workload [L202]. MegaScale-Infer reports a large production footprint and separate controlled gains [L201]. Deployment demonstrates feasibility. The incremental return on separation still depends on the starting width, allocated devices and target.

## F. What transfers across models and workloads?

The frequency of communication matters as much as the payload. A prompt handoff happens once per phase transition. Expert activations cross repeatedly during generation [L201]. Vision embeddings can be large before the first token, with about 332 MB per request in one image workload [L207]. Adding encoders can defer queue growth there, while longer outputs can shift contention back to decode [L245]. The appropriate comparison varies image count and output length independently.

A sparse method that fetches selected state can accelerate the second token [L35]. An exact full-prefix fetch [L307] has a different quality contract. Hold retrieval quality and task completion fixed before treating their byte counts as interchangeable.

## G. What has matured in production?

There is deployment evidence for phase separation [L20] and expert pooling [L201]. Lease renewal has a merged change [L22] and a documented dependence on forward loop progress [L1]. Dynamo merged peer cancellation [L50]. These are concrete controls to include. They leave separate questions about queued cancellations [L14], state retained during topology changes [L13] and whether a reported failure persists after transport recovery [L16]. Issue reports establish possible sequences under particular configurations. They supply no denominator for fleet risk.

## H. Which measurements can reverse the ranking?

Count each original request once and link every attempt to it. Preserve arrival, admission, first and second token delivery, worst gap, completion, cancellation, transfer settlement and safe memory reuse. Separate client withdrawals from server failures. A reported abort returned as ordinary completion [L17] and connector timings restricted to successes [L66] illustrate two ways a latency graph can improve while service deteriorates.

With 200 gaps, one 800 ms pause among 199 gaps of 20 ms gives a mean of 23.9 ms and a nearest-rank p99 of 20 ms. A client with a 100 ms maximum gap still loses. The join study reports 35% meeting its joint target against 15–16% in a split comparison [L37]. Relative improvement and the remaining distance to a deployment target both matter.

## I. Which technology changes move the boundary?

Faster links reduce the absolute TTFT advantage of compression over simpler quantization in CacheGen [L306]. With fast transfer, using the GPU for retrieval can regain a TTFT advantage [L307]. Shared CXL memory changes the copy path, but the TraCT evaluation uses two hosts [L304]. The related thesis [L9] belongs to the same research effort. Rack-wide contention requires separate evidence. Likewise, the near-memory expert design reports modeled benefits and flags endurance and yield risks [L211]. A hardware case needs a residual bottleneck after placement, overlap and software compression have been tuned.

## J. What can adjacent systems contribute?

Breakwater uses queue delay to issue credits [L41]. For inference, a request can leave the queue while retaining a large allocation. Charge both pending work and retained bytes, then compare against a simple retry cap [L56]. Patronus offers a distinction between remote access permission and the application's desired lifetime [L45]. That distinction explains why freeing a waiting thread and recycling its target memory require different evidence [L18]. Incident studies of persistent overload [L42] suggest a useful diagnostic. After the original disturbance ends, identify the extra work sustaining overload and whether limiting it restores service. Ordinary backlog drain is a competing explanation.

## K. Where are the physical and economic limits?

Suppose a model stores keys and values for 32 layers, eight KV heads per layer, 128 elements per head and two bytes per element. That is 128 KiB per token. For 8,192 uncached tokens, one full handoff moves 1 GiB. Across a single shared 25 Gb/s link, ideal serialization takes about 344 ms. At 400 Gb/s it takes 21.5 ms. With 100 ms of independent work available after all bytes become ready, the slow link still exposes about 244 ms at best. Even perfect overlap across requests leaves the slow link below three such handoffs per second. Count only bytes actually crossing that link after sharding and reuse [L104]. DistServe can keep matching stages local despite slow links elsewhere [L102].

At a sustained two such requests per second, an extra half second of holding the full allocation costs 1 GiB on average. This follows from arrival rate times retention time times bytes. Correlated delays can require much more at peak. The reservation model in [L116] explains why nominal decode capacity can fall even before any new decode step runs.

For a fixed service target, compare qualifying completions per hour divided by the hourly cost of all allocated devices, host memory, transport and redundancy. A hypothetical 20% gain in qualifying completions with 25% higher cost yields 0.96 times the original completions per dollar. The same cross-site study appears twice [L114] [L313]. Its modeled 54% throughput gain at equal GPU count falls to about 15% at equal cost. An independent power constraint can change the feasible pool sizes again. At 128 kW only 18 of 101 nominal expert-split leads beyond the model's uncertainty range persist with finer phase allocation [L109]. Rated power, measured energy and rental price answer distinct decisions.

## L. When should the simpler design win?

At full cache capacity the retention policies in [L317] converge. At tighter capacity, the paper's ShareGPT discussion and Table 1 disagree on whether the hit rate beats LRU. Leave the direction unresolved and separate hits from actual time saved. A very long reusable prefix can restore DRAM's lead over SSD [L308]. An always-local append is competitive in [L113]. These are useful stopping conditions. If every needed prefix fits, every returning turn finds its decoder available or a single feasible deployment consumes the budget [L111], increasingly precise ranking may change no action. Quantify how often two feasible choices differ enough to affect a deadline before pricing a predictor.

## M. What deserves reconsideration?

Several alternatives have changed form. Colocation now includes tuned chunking [L103] and selective borrowing [L112]. Remote storage can combine loading and recomputation, though the I/O delays in [L305] are simulated. Standalone drafting has a closed proposal describing an internal prototype [L243], a separate measured implementation with host staging [L205] and evolving engine support for speculation [L246]. Closure documents a project decision. It cannot establish abandonment of the approach. Reconsider these choices when a specific constraint changes, such as the bytes required per accepted token or how long a destination remains reserved after cancellation. That gives a negative result a useful boundary too.
