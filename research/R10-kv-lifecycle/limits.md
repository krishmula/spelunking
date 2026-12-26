# What authors actually left open

Use the author columns of [movement](frontier/move-matrix.tsv) and [reuse](frontier/reuse-matrix.tsv), the [representation list](frontier/rep.md#author-limitations-and-future-work), and the explicit author notes in [hardware](frontier/kernels.md) and [adjacent](frontier/adjacent.md) alongside this register. U in a matrix means no attributable statement extracted. All paraphrases below. The final column is our reading.

|Locator|Author limitation or future direction|Why it changes the search|
|---|---|---|
|[L2] discussion of CPU swapping|Leaves more sophisticated policy including swapping to future work.|Cross-check [L201] and [L209] before calling it open.|
|[L4] Limitations|Survey may miss work and has no original experiments.|Survey cross-tabulations cannot identify joint speedup.|
|[L7] closing discussion|Append-only needs only the last checkpoint. Calls for efficient extraction and restoration in serving.|[L19] and [L703] make that an implementation comparison.|
|[L9] Limitations|Forgetting need not hold. Qwen uses 128 replay tokens where OLMo needs more, calibrated offline.|Compare exact recovery on persistent dependencies.|
|[L13] Future work and retained-path appendix|Match usable capacity, vary admission and retention, isolate continuation divergence.|[L601] and [L701] materially weaken a broad attribution study.|
|[L702] Discussion and Limitations|Simulated quantization. Need kernels preserving residual semantics. Most language modeling runs span 256 decode tokens, with 1024 checks on two sizes. GSM8K one size, one seed.|Quality evidence cannot establish runtime benefit.|
|[L705] Limitations|Zeroed visual keys still take softmax mass. State zeroing leaves convolution history. Most interventions act once.|Test actual removal and repeated quantization separately.|
|[L707] §6|Only Qwen3.5 4B and 9B pair, systematic shared serving evaluation pending.|A deployment challenge if contention changes the reconstruction crossover.|
|[L402] Discussion|Reasoning and global scheduling proposed.|[L123] and [L207] cover parts separately. No automatic joint contribution.|
|[L304] §6|Disentangle persistent retention from recreation.|[L327] puts the assumed write path in doubt.|
|[L314] p22|Cascading rematerialization.|[L315] weakens assumptions about identifying useful segments.|
|[L311] discussion|Shared public prefixes complicate responsibility.|[L715] makes metering choice an explicit baseline.|

Repeated themes are real implementation cost, workload-dependent validity, and separating storage from causal use. They are directions for review, not endorsements of novelty.
