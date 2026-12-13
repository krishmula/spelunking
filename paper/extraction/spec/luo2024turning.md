# Token Recycling: Turning Trash into Treasure: Accelerating Inference of Large Language Models with Token Recycling
- bibkey: luo2024turning / group: lookup-draft / year: 2024 / venue: ACL 2025
## Problem
Retrieval drafts need large stores and slow lookup. Candidate tokens that the model computes and discards at each decode step go to waste.
## Mechanism
Store the top candidate next tokens for each token in an adjacency matrix. Build a draft tree from the matrix with a breadth-first search. Verify with tree attention. Update the matrix with new candidates from each decode step.
## Step budget part
No draft model. Adds an adjacency matrix under 2 MB and a wider verification pass over a static draft tree.
## Evaluated under
- Hardware: a single A100-80GB and 128 CPUs.
- Models: Vicuna 7B, 13B, 33B and Code Llama 7B, 13B, 34B.
- Benchmarks: SpecBench and MBPP.
- Batch size: batch 1 only ("greedy decoding with a batch size of one").
- Prompt length: not found.
- Sampling: greedy only.
- Baselines: earlier training-free methods (REST and prompt lookup among them) and Medusa.
## Results
About 2x speedup across model sizes at batch 1; about 2.3x on code. More than 30% above earlier training-free methods and about 25% above Medusa on SpecBench.
## Limits
The authors state the draft tree is static. Ledger (R04:L112, R08:L103): no analysis of sharing across requests or tenants; nothing shows batch size above 1 was tried.
## Stated future work
"In constructing the draft tree, we use a static tree structure. However, a dynamic tree could be employed instead", which the authors plan to address in future research.
## Engine support
research code only (the arXiv comment says it is merged into SpecBench, which is a benchmark and not a serving engine).
## Sources
- Ledger rows for this paper: R04:L112, R08:L103
- Fetched in this run: https://arxiv.org/html/2408.08696, https://arxiv.org/abs/2408.08696 ; arXiv API record for arxiv:2408.08696
