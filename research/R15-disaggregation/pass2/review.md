# Independent review, 26 December 2026

All four Kstack panel entries received the same three cards, constraints, current ledger and adversarial checklist. The two usable reports independently identified the same simple controls. This is a synthesis. No reviewer quote is used as source evidence.

|Provider and model|Result|
|---|---|
|Anthropic claudeAgent, claude-opus-5-5, medium requested, effort not confirmed by reviewer|Complete. Restrict C6 to renewal coupling and compare fail plus retry budgets. C7 close to rejection, C8 must clear isolation.|
|Antigravity Gemini 4 Neon medium|Complete. C6 needs evidence of induced failures, reject C7, C8 conditional on defeating hardware priority.|
|OpenAI codex_codex_work gpt-6.3-astra medium requested|Credit exhaustion after preliminary leads. No verdict counted.|
|Cursor grok-4.7 medium requested, execution model unconfirmed|Only a progress sentence returned. No usable review.|

Native frontier and synthesis subagents inherited the Codex session model. No separate effort confirmation. Two later native checks stopped on credit exhaustion. The lead performed the code and metric checks directly.

## What was searched

* Opus searched disaggregated prefill/decode KV transfer failure, fallback, overload and retries, NIXL timeout and collapse, shared NIC all-to-all interference in 2026, goodput, survivorship bias, failed requests and ranking. New leads reopened as [L504] [L505] [L540] [L541].
* Gemini searched default policy, overload and recompute, retry amplification, admission credits, coordinated omission, SLO tail sampling, benchmark selection, AIPerf and GenAI-Perf, shared NIC and traffic classes including DeepEP, SGLang and vLLM, RDMA priority and head-of-line blocking. New leads reopened as [L501] [L502] [L503].
* Lead rechecked source code [L507] through [L512], issue and merged fix [L515] [L516], and the newer parallelism record's leads [L513] [L514] [L542] [L543] [L544] [L545]. The original RFC's status cannot resolve a config default. The pinned type declaration does [L509]. The abstract and PDF for IACC differ in headline gains. Use the versioned methods, not a pooled number. The topology-aware paper [L541] describes projections, not an executed cluster test.

## Adjudication

|Attack|C6|C7|C8|
|---|---|---|---|
|Novelty|Both narrow to induced expiry following local recovery. Existing fail switch [L509] is decisive against generic fallback.|Gemini kills, Opus narrows. [L502] [L540] already count failures.|Both leave timing open. Consumer-aware rates already studied [L542].|
|Adjacent|RPC budgets [L41] [L56] required by both.|A receipt with a logical ID handles retries directly.|Both flag QoS [L503] [L504].|
|Combination|Open only if one recovery delays unrelated renewals [L508].|Joining attempts explains a cause without changing delivered outcomes.|Only pre-classification blocking or missed deadlines might remain [L513].|
|Simplicity|Both demand fail plus bounded retry, static headroom and token caps.|Kill. For a given sample, complete client receipts directly determine the ranking. No independent sampling advantage established.|Kill general benefit. Small batches and traffic classes already remove nearly all observed step stretch [L513] [L514].|
|Scale|Open. Spare decoders can absorb the shock.|Rare faults need more samples either way.|More groups can desynchronize bursts.|
|Oracle|Open. Remove only downstream misses, never the initiating outage.|No information added to a complete observed objective.|Little mean headroom in the strongest examined control. Tail remains unknown.|
|Correctness|Require safe release and one committed stream [L49] [L80].|Count client delivery, cancellation and errors [L17].|Keep dispatch and quality unchanged [L77].|
|Feasibility|Need paired fault events and hosts. Local inspection complete.|Mac can audit metric semantics. Additional GPU budget unjustified.|Real fabric controls required. Access alone would not rescue it.|
|Relevance|No prevalence denominator for the opt-in policy.|No identified population where receipts cost more than the join.|Real interference exists, residual harm unclear.|
|Scoop|High from [L112] [L516].|High from [L502].|High from [L318] [L542].|

No second model confirmed a public gap. The two reports agree on the kill conditions. Evidence to reverse these decisions is specified in [proposals](../proposals.md).
