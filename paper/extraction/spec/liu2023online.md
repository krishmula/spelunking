# Online Speculative Decoding (OSD): Online Speculative Decoding
- bibkey: liu2023online / group: separate-draft / year: 2023 / venue: ICML 2024
## Problem
A fixed draft model predicts the target poorly when queries are diverse or drift over time, so acceptance is low.
## Mechanism
While serving, when the draft proposes a wrong token, the draft and target distributions are stored in a buffer. When the buffer is full or old, the draft is updated by distillation. Several draft models can be kept and each query is routed to the draft that fits its distribution. The target stays fixed.
## Step budget part
Adds the usual draft forward passes at serving time, plus gradient updates of the draft on spare compute. The ledger notes updates run only when traffic is not at a spike (R05:L111). Several drafts raise memory by 2% to 10% according to the paper.
## Evaluated under
- Hardware: a single A100-80G, with llama.cpp.
- Pairs: LLaMA-160M draft with Vicuna-7B target; TinyLLaMA-1.1B draft with Vicuna-33B target; T5-small 80M draft with Flan-T5-XL 3B target.
- Batch size: batch 1 only (tables state "single A100-80G with batch size 1").
- Prompt length: one latency test fixes the prefix at 512 tokens, draft length 5, and varies output length from 16 to 2048.
- Sampling temperature: not found.
- Baseline: a draft distilled offline on 10% of the data, and inference without speculative decoding.
## Results
Token acceptance rate rises by 0.1 to 0.65, giving 1.42x to 2.17x latency reduction. Per-dataset speedup gains for Vicuna-7B with the LLaMA-160M draft: 2.42x, 1.43x, 1.64x and 1.22x.
## Limits
The paper is a prototype. Ledger (R05:L111): it does not measure how much spare compute exists or how training interferes with serving. Ledger (R06:L14): it does not consider target updates or how updated drafts are deployed without disrupting serving. All measurements are batch 1.
## Stated future work
The best distance metric and sampling method "varies depending on the task and model, and we leave it to future work to find the best combination". On multiple drafts: "leave it to future research to decide the optimal number of draft models and the best classification strategy".
## Engine support
research code only (github.com/LiuXiaoxuanPKU/OSD, prototype on llama.cpp; no ledger row shows a merged engine feature).
## Sources
- Ledger rows for this paper: R05:L111, R06:L14
- Fetched in this run: https://arxiv.org/html/2310.07177 ; arXiv API record for arxiv:2310.07177
