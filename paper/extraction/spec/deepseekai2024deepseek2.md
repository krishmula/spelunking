# DeepSeek-V3 MTP: DeepSeek-V3 Technical Report
- bibkey: deepseekai2024deepseek2 / group: self-draft / year: 2024 / venue: arXiv
## Problem
The report introduces a training objective that predicts more than one future token, mainly to improve the model. Inference speed is a side use.
## Mechanism
An MTP module of depth 1 predicts the token after the next one. It keeps the causal chain, and shares the embedding and the output head with the main model. At inference the module can be dropped, or reused as a draft for speculative decoding.
## Step budget part
Adds one forward pass of a small MTP module per decode step and one extra position to verify. The Nightjar paper (arXiv 2512.22420) states that the 14B MTP draft of the 671B model takes 1.4 GB per GPU on a 10 H100 deployment.
## Evaluated under
- Hardware for the MTP speed figure: not found.
- Model: DeepSeek-V3 (671B total, 37B active per token).
- Batch size: not found.
- Prompt length: not found.
- Sampling temperature for the MTP figure: not found.
- Baseline: decoding without the MTP module.
## Results
"the acceptance rate of the second token prediction ranges between 85% and 90% across various generation topics". This gives 1.8 times tokens per second.
## Limits
Ledger (R04:L7): the report gives no MTP KV or memory cost at serving, no dependence of the 1.8x on batch size, and covers depth 1 only. Ledger (R06:L143): placement of the MTP module under expert parallel inference is not detailed.
## Stated future work
not found for speculative decoding. The report only says "we can also repurpose these MTP modules for speculative decoding to further improve the generation latency".
## Engine support
merged in vLLM and llama.cpp. vLLM docs list it as a speculative decoding feature (R04:L128, R04:L27); llama.cpp has a draft-mtp mode, shown by issues #25618 and #26425 (R06:L25, R06:L26).
## Sources
- Ledger rows for this paper: R04:L7, R06:L143, R07:L47
- Fetched in this run: https://arxiv.org/html/2412.19437, https://arxiv.org/html/2512.22420 ; arXiv API record for arxiv:2412.19437
- Engine and other ledger rows: R04:L128, R06:L25, R06:L26
