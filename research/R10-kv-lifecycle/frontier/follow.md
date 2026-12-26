# Second independent index sweep

DataCite titles led to the following PDF checks. Claims in ledger are author reports. Join literature.tsv for authors and dates. See PDF abstracts unless located here. Other evaluation and release details remain unchecked.

|ID|Evaluation and mechanism|Independent test of scope|
|---|---|---|
|L701|Qwen2.5 derivative, 200 GPQA items on B200. Same token prefixes and exact replicas, BF16 vs FP32. 166 suffix differences but one point aggregate accuracy difference. All 48 layers transplanted, 24/24 and 43/43 divergent continuations follow donor.|Limits section isolates construction. No license to assign effects to a particular recurrent checkpoint.|
|L702|Table 1 Qwen3.5 4B, A100 40 GB, WikiText-2, 200 GSM8K, 4k and 16k retrieval. 4-bit KV with 6-bit state relative to BF16 at 512, 0.04 nats delta.|Request-local residual and kernel costs must count toward live bytes and step time.|
|L703|A800 replay analysis. Chat, agent loops, document QA, tree search. Known forks and turn ends let replay bypass costly splits. Reports median TTFT down 16–89% over exact caches.|Predictable boundaries are a strong baseline. Include edits away from turns.|
|L704|B200, two public agent traces and a production trace. Joint management of layer types, 2.8–7.1× throughput claim. Bound refers to miss penalty.|Distinguish miss cost from end-to-end objective. Compare joint admission.|
|L705|Qwen3.5 0.8B and smaller validation sample on 4B. A100 40 GB, DocVQA, ChartQA, TextVQA, POPE. Remove KV, recurrent and convolution state. At matched bits, dense 4-bit retains more reading utility than quarter-token 16-bit.|Check nonreading tasks and history. A KV-only intervention leaves other carriers.|
|L706|Four hybrid models, five workloads, eight H20-3e platform. Position-independent caching for assembled prompts, mean 3.25× TTFT improvement claimed.|Match segment origins and order, test distant dependencies.|
|L707|H100 pairs, source available, 4B and 9B transfers. Abstract reports 91–98× and 68–73× cache-ready speedups over target prefill.|Exclude neither source creation nor format compatibility from system cost.|
|L708|A800 eager with async scheduling off, Qwen3.5 and Nemotron series. Change traversal and admission, reported mean latency down 3–24% vs Radix.|Scheduling changes the price of a hit even without changing count.|
|L709|Theory. Fully online deterministic nonpreemptive flow time, growing memory. Linear worst-case ratio via one blocking long request and later wide short jobs.|Does not set typical loss under preemption, stochastic arrivals or bounded lengths.|
|L710|Llama 3.1 8B and Qwen2.5 7B, SnapKV and matched budget alternatives. Exploratory 288 documents. Decompose mismatch under maximal coupling.|Coupled mismatch is not application error. Pair with actual task utility.|
|L711|Pipeline parallel prompt and token separation, streaming, larger feasible batches and fast recovery. Abstract speed claim is under no failure.|Compare time to restore and repeated stalls separately.|
|L712|Fig 5 tool delays, Table 5 OpenHands. Llama 3.1 8B and 70B, Gemma 3 12B. A100, H100, B200. TTL plus program FCFS reported beneficial.|Separate prediction from queue order and test long absences.|
|L713|System configuration simulates eight A100 80 GB, BurstGPT, Azure, ShareGPT. Reported cost and p99 under length uncertainty.|Reservations for future growth do not prove physical release under faults.|
|L714|Factual RAG, Llama, Qwen and Mistral. RTX 5090 batch 1 timing. Contiguous repair recovers at least 0.94 of post-edit answer margin at primary budget. Adjacency matters.|Near-edit recovery can disappear with remote dependencies.|
|L715|§§4–5,9 CPU and H100 vLLM, configured 2–16 requests/s. Billing reconciliation and token versus device load. Authors report code and raw data.|Cost attribution is distinct from protecting capacity against churn.|
|L716|HotpotQA §2.3.1 F1 19.7 to 34.7 diagnostic. One A800 80 GB evaluation. Target pairs of coherent chunks rather than independent positions.|Oracle supporting spans are not available to the deployed selector.|
