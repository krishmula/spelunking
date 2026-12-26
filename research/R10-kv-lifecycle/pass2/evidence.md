# Closest checks from review

Claims are author reports. The accompanying checks.tsv records excerpts. Additional independent challenges are in frontier/follow.md.

|Source|Setting and claim|Boundary|
|---|---|---|
|L603|DASC Table 1, §5.1 and Appendix A.2. Fixed cached prefixes, five needle depths and 100 examples per depth. Replace components. Kimi-Linear 48B and Qwen3-Next 80B on eight Hopper GPUs TP8 BF16. On Kimi-Linear, refreshing a bounded suffix reaches 66.59–68.00% MMLU-Pro vs dense 67.50%.|Component intervention is established. Reproducibility statement describes selection and storage. No independent implementation check.|
|L604|Flide abstract and Setup. Fork exact state at a common trunk. One H200, cleared caches, independent tags. RACE, QuALITY and additional tests against vllm-jev. Reports up to 9.5× query speed. Code pointer github.com/OmniJev/flide.|Exact decision baseline. Distinguish ranking a finite set from unrestricted generation.|
|L615|InferaSim abstract. Eleven anchors across vLLM, SGLang and ATOM on MI355X. Reported split deployment throughput within 5.5%.|Strong calibrated planning baseline. Test fine boundary effects in held-out workloads.|
|L616|Obligo §4.1, Table 2, Appendix A.3. Charge pages needed at return even if evicted, anticipate edits. Five trace families, A800 80 GB, Qwen3.5 27B TP2 and smaller models, Nemotron-H 9B. Reports 14–31% higher mean peak online goodput than FlashStates under matched admission with waits.|Opportunity depends on edit predictability and whether waits overlap pressure.|
|L629|SHIFT abstract. User-space cross-NIC recovery in rdma-core tested on PyTorch training.|Training stalls are adjacent. A reconstructed channel alone does not identify a safe destination lifetime.|
|L630|Varuna abstract. Piggyback completion records and selectively recover after link failure. Reports 0.6–10% steady-state latency cost in applications including TPC-C.|Transport progress and application cancellation have different completion conditions.|
