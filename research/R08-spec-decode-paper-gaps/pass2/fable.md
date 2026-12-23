# Pass 2 review: claude-fable-5-1 (provider default effort, confirmed by host)

Full text lives in the child thread "R08 pass 2 reviewer (Fable)". Condensed verdicts and leads:

- C3': KILL. Clustered-sampling arithmetic (intra-request routing correlation about 0.3 from L240): per-rank max/mean
  rises 0.7 points at EP8 batch 256, 1.6 at EP64 batch 64, 3 at EP64 batch 16; all under 10. Structural skew without SD
  is far larger and per-step splitters (LPLB, Waterfill, Relief) absorb it; vLLM EPLB statistics already include
  verify tokens. MTP+EPLB issues are accept-rate bugs (SGLang PR #28982).
- C4': survives Novelty only. LRAgent, PReCache, ForkKV share cross-adapter KV near-losslessly; aLoRA exact for
  retrainable adapters; Callo's end-to-end gain is 1.05-1.19x. Would change mind: acceptance near Callo's 65% on pairs
  where LRAgent-style sharing loses more than 3 points, plus a TTFT-bound workload.
- C5': KILL the margin. Accepted draft steps must still be prefilled by the target; bound about 1.47x at batch 16 vs
  EAGLE-3 1.64-1.80x on Qwen3-8B reasoning (L172) and 1.3-1.4x at batch 32-64 in SGLang. ConfSpec loses to PLD on Qwen3.
- C9': no rejection on merit; ownership risk high (SparseSpec authors wrote the design). Sharper question: does MTP/EAGLE
  head acceptance survive conditioning on sparse-attention hidden states? Composition from Qwen3-8B H100 numbers:
  1.25x / 1.46x / 1.63x over SparseSpec at 1.5 / 2.0 / 2.5 accepted per sparse pass (batch 16, 32k); loses about 28%
  near GEMM saturation. Comparator must be ASPIRE-class and EAGLE-3 alone.
- Ranking: C9' > C4' > C5' > C3'.
