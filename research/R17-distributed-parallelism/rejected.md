# R17 rejected and set-aside candidates

18 cards were written from 71 gaps. Seven were rejected in the first review, four were set aside, seven went to the second review, and four of those were rejected. "Rejected" means as a thesis or paper question. Each row says what would reopen it. The last three are in [proposals.md](proposals.md). Full arguments: [pass1/](pass1/), [pass1/lead-checks.md](pass1/lead-checks.md), [pass2/synthesis.md](pass2/synthesis.md).

## Rejected

| Card | Question | What ended it | Reopen if |
|---|---|---|---|
| C03 | Predict the best scaling fix at an unmeasured GPU count | Timing the target shard shape on one GPU covers the known surprises [L588]. Surprises appear at eight GPUs, which we cannot reach | An eight-GPU node, and several cases where shard-shape timing ranks fixes wrongly |
| C04 | Shift load, eject or ignore one slightly slow GPU | At a 5% slowdown, perfect shifting beats ejecting by at most 6.35% at 16 ranks and 3.07% at 32 (calc), before work that cannot move. Speed-aware placement exists [L227][L351] | Traces show slowdowns lasting minutes, so the cost of ejecting dominates |
| C05 | Different layouts per layer type in hybrid models | Done, up to 1.78 times cheaper than the best feasible rival [L109] | Hybrid layers whose best layouts differ inside one GPU group by more than about 5% of step time |
| C06 | GPU count for quantized weights | The card had the error backwards. A lower bound on step time picks too few GPUs. Measuring three widths is trivial | A setting with many widths where measuring each is expensive |
| C07 | Cost of idle expert-parallel ranks | An idle rank holds experts its peers need [L636]. Partial idling is at most 1.45% of GPU time at two requests per rank (calc) | Experts replicated on every rank, so that one can leave |
| C09 | Link contention left after small chunks and priorities | Measured on two nodes: 0.3% longer steps with 2 MiB in flight, 0.1% with a separate class [L677] | p99 per step or expert weight moves show more than 5% |
| C10 | Choose draft branches by the busiest expert rank | Perfect knowledge saves about 2 to 5% of busiest-rank expert reads (calc, `tools/bounds.py`), under 3% end to end by the reviewer's estimate. The target was 10% | Models with few expert layers |
| C13 | Repaired pipelines against tensor parallelism | Compared on vLLM 0.29.0 over two networks [L341]. The speculation bug is fixed [L641][L642][L643] | A network or scale outside [L341] |
| C14 | Expert group width counting failures | Restarts cost under 0.01% of time at published failure rates (calc) | Whole-node outages with no spare capacity |
| C16 | Attention and experts on different chips | Answered with a model: 0.48 to 1.82 times by budget and target [L664] | Access to such hardware. A physical test against tuned wide expert parallelism is still missing |
| C18 | Fetch expert weights during decode | Break-even needs 12,288 to 65,536 tokens per GPU per step (calc). Prefill only, as [L220] says | Never for decode at known link speeds |

## Set aside

Not disproved. Too little left, or dependent on another result.

| Card | Question | What is left |
|---|---|---|
| C08 | When to switch expert balancing off | TensorRT-LLM already compares predicted gain with copy cost [L648]. Left: a 3% gain on drifting traffic across nodes |
| C12 | How many ranks hold a hot prefix | Two systems use two [L392][L647]. Left: groups wider than 16 ranks |
| C15 | Compress KV during bursts and drop TP | Fixed 8-bit KV matches TP2's KV room. Revisit if C01''' finds a real gap |
| C17 | A fleet with mixed TP widths | Already scheduled by [L627]. A third width needs at least seven GPUs |
