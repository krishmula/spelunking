# Implementation audit

Public main snapshots read December 25. The branch can drift. SHA-256 fingerprints identify the retrieved files. Verify again at any future experiment revision.

|Source|Observed location|Implication|
|---|---|---|
|[L481] scheduler.py, 996, 0762cb27b4770eb78754752803c68aee296de0f56ecbc5c500397943ad6af58f|passes lookahead into allocation|Capture the scheduled budget separately from accepted length.|
|[L480] kv_cache_coordinator.py, 132 and 210–233|creates a block pool and sums manager needs|A logical group need not be a private physical pool. Replay the actual allocator.|
|[L482] kv_cache_manager.py, 730–768, db08167f811043985df7928a63c18f4eaf0754d003d43464032b178c1e7e4abc|optional watermark and full-sequence checks|A waiting request can need more than its next chunk. Check configuration before attributing a stall.|
|[L483] single_type_kv_cache_manager.py, 2588–2658, ac5815ca3f629ec6616766bca73f5ef6c5a17e68e539067c1c1a863a3245cc38|MambaManager accounts for speculative blocks and relocation|Do not generalize this path to every attention manager.|

Read [L336] and [L484] separately. One report involves releasing draft blocks and replaying. The later DFlash layout had no separate draft group to release. It unmapped KV while idle after warmup. At 30 requests, capacity-capped ordinary service almost reproduced the speculative penalty (worst TTFT 44.7 versus 45.0 seconds), and the return restored 11.2 seconds. At 36 the report gives 47.4 rising to 51.0 seconds. These are issue-author figures, three waves in the first comparison. They establish neither an online return path nor a portable threshold. Compare [L459] hybrid slots, [L412] pool separation, [L411] bounded replay, [L450] drafter offload and [L477] shorter history before proposing new allocation logic.

Other recurring failure types include a dispatch cliff [L333], the graph configuration itself [L346], prefix alignment [L345], and arithmetic changing with verification shape [L406]. An issue demonstrates a report. A pull request demonstrates a proposed implementation. Neither alone establishes a released default or a rate of occurrence.

## Three implementation checks

- vLLM documents two distinct choices. [L81] changes the proposed depth with batch size. [L80] ranks verification slots by survival across requests under a profiled budget. Include both where compatible. Neither objective directly minimizes metered energy.
- TensorRT LLM [L82] lines 187–197 describe a folded DFlash head. Less traffic per draft can consume memory otherwise available for KV and change numerical rounding. Log the fold decision.
- SGLang [L83] lines 451–462 document MTP through EAGLE and call out graph capture sizes and active request caps. Sweeping external load without verifying those limits can benchmark a configuration artifact.
