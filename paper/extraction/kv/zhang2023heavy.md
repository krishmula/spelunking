# H2O: H2O: Heavy-Hitter Oracle for Efficient Generative Inference of Large Language Models
- zhang2023heavy / token-eviction / 2023 / arXiv
## Problem
KV cache memory grows linearly with sequence length and batch size. The paper's example: a 30B model at batch 128 and length 1024 needs 180 GB of KV cache.
## Mechanism
Keep a fixed budget made of recent tokens plus "heavy hitter" tokens with the highest accumulated attention score. Evict the rest greedily at each decode step. The paper frames eviction as a dynamic submodular problem with a guarantee under assumptions.
## Step budget part
Bytes read per decode step. Attention reads only the kept tokens; the smaller cache also raises the batch size that fits.
## Evaluated under
Accuracy: 1 A100 80GB; OPT, LLaMA, GPT-NeoX-20B on 8 HELM and lm-eval-harness tasks. Throughput: 1 T4 16GB with OPT-6.7B and OPT-30B following FlexGen settings, with CPU offload when needed; synthetic prompts padded to equal length and fixed output length; also XSUM. 1 A100 80GB for sequence lengths up to 10K. Baselines: DeepSpeed Zero-Inference, Hugging Face Accelerate, FlexGen. Batch size varies per system ("effective batch size" reported per row).
## Results
With 20% heavy hitters, throughput up to 29x, 29x and 3x over DeepSpeed Zero-Inference, Hugging Face Accelerate and FlexGen on OPT-6.7B and OPT-30B (R03:L104). At equal batch size, latency up to 1.9x lower than FlexGen.
## Limits
Ledger: baselines are offloading systems, not paged engines; needs attention scores that fused kernels such as FlashAttention do not return; benign benchmarks only (R01:L40, R03:L104). MLSys 2025 measured H2O prefill at 0.58x and decode at 0.69x of baseline at TP=2 in a serving stack (R03:L98).
## Stated future work
"future research efforts can be directed towards leveraging the characteristics of H2 to devise an offloading policy" (for MLP block parameters).
## Engine support
research code only. vLLM RFC #5751 for a sparse KV framework is open and unmerged (R03:L114); RFC #12254 naming H2O is closed (R01:L101).
## Sources
R01:L40, R03:L104, R03:L98, R03:L114, R01:L101; https://arxiv.org/html/2306.14048.
