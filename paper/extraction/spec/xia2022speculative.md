# SpecDec: Speculative Decoding: Exploiting Speculative Execution for Accelerating Seq2seq Generation
- bibkey: xia2022speculative / group: foundations / year: 2022 / venue: arXiv
## Problem
Autoregressive decoding of seq2seq Transformers has low parallelism. Earlier draft then verify work gave only 1.4x to 2x.
## Mechanism
Spec-Drafter is an independent model built for fast and accurate drafting of a block of tokens. Spec-Verification checks the drafted tokens with the autoregressive model and relaxes the strict top-1 match rule so that more drafted tokens are accepted.
## Step budget part
Adds one drafter forward pass per decode step and the drafter weights in GPU memory. The paper says the extra memory is mostly the drafter weights and does not grow much with batch size or sequence length.
## Evaluated under
- Hardware: one Nvidia Tesla P100 (16 GB) with fairseq; a T5-large test used one A40 with fp16 and greedy decoding.
- Target: Transformer-base (6 encoder and 6 decoder layers). Drafter: 12 encoder layers and 2 decoder layers.
- Tasks: machine translation (WMT14 EN-DE and others) and abstractive summarization (CNN-DM).
- Batch size: the main speedups are single-sentence latency; Figure 5 gives a latency versus throughput curve over several batch sizes on WMT14 EN-DE, and the memory appendix discusses batch 32.
- Sampling: compared against greedy and beam search decoding.
- Baseline: autoregressive greedy and beam search; Blockwise Decoding.
## Results
About 5x speedup on Transformer-base with quality comparable to beam search. Ledger (R06:L209): on the P100, SpecDec drew 110 W against 86 W for autoregressive decoding (28% higher) but used 6.05 Wh against 25.54 Wh for 3000 sentences.
## Limits
The authors state that the extra Spec-Drafter "brings additional memory cost at test time", so the method suits cases where GPU memory is abundant. Spec-Verification lets the output differ slightly from greedy decoding, so it is not exact. Ledger (R06:L209): old seq2seq non-autoregressive drafter, P100, batch effects not studied, power is an average and not per phase.
## Stated future work
not found
## Engine support
research code only (the abstract points to github.com/hemingkx/SpecDec; no ledger row shows engine adoption).
## Sources
- Ledger rows for this paper: R06:L209
- Fetched in this run: https://arxiv.org/html/2203.16487 ; arXiv API record for arxiv:2203.16487
