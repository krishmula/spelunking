# Second review: what four models said, and what the lead decided

Reviewers worked alone from [brief.md](brief.md) and did not see the first review. Full texts: [Grok 4.7](grok-4.7.md), [GPT-6.3 Astra](gpt-6.3-astra.md), [Gemini Neon](gemini-neon.md), [Claude Opus 5.5](claude-opus-5.5.md).

| Card | Grok 4.7 | GPT-6.3 Astra | Gemini Neon | Claude Opus 5.5 | Lead decision |
|---|---|---|---|---|---|
| C01' | Keep, rank 1 | Narrow, rank 1 | Narrow, rank 4 | Narrow, rank 2 | **Narrow to C01''** |
| C02' | Narrow, rank 3 | Narrow, rank 2 | Keep, rank 2 | Narrow, rank 1 | **Narrow to C02''** |
| C03' | Keep, rank 2 | Narrow, rank 3 | Kill, rank 5 | Kill, rank 5 | **Kill** |
| C04' | Narrow, rank 6 | Narrow, rank 6 | Kill, rank 7 | Kill, rank 7 | **Kill** |
| C06' | Kill, rank 7 | Kill, rank 7 | Kill, rank 6 | Kill, rank 6 | **Kill** |
| C09' | Narrow, rank 4 | Narrow, rank 5 | Narrow, rank 3 | Kill, rank 4 | **Kill** |
| C11' | Narrow, rank 5 | Narrow, rank 4 | Keep, rank 1 | Narrow, rank 3 | **Narrow to C11''** |

## Why, by card

**C01'.** Two reviewers independently reject the selector: four GPUs have three layouts, so measuring all of them is easy (Neon, Opus). Three say migration between replicas is the real rival (Grok, Neon, Opus). Opus found that [L7] measured the stranded share: 7.9% of cluster memory on average in a busy period with load-aware dispatch, 0.7% with migration. The lead confirmed both numbers on page 15. They are shares of memory, not goodput, on 16 replicas of a 7B model. Astra adds that equal KV room does not isolate stranding, because TP also changes speed, and asks for a replay that keeps replica speeds and relaxes only the separate limits. Neon says matched room is artificial. What is left is attribution, at natural and matched room, with migration as the rival.

**C02'.** All four accept the bound as the contribution. Two demand a fixed mix of layouts as a rival (Neon, Astra). Two say [L3]'s policy is the one to beat (Grok, Opus). Neon calls beating it by 10% unrealistic. [L380] shows 23 to 29% for perfect switching over fixed layouts, on ten minutes. [L680] supplies a provable bound for switching, without latency targets. The lead confirmed all three in the text.

**C03'.** Killed on Simplicity and Scale. Neon and Opus: the known surprise in [L588] is padding of a small shard, which one GPU can time directly at the target shape. Neon: TP1 and TP2 traces carry no sign of a kernel change at TP8. Astra: fitting on TP1 and TP2 leaves one observed collective width. We have no eight-GPU switched node. Grok would keep it. **Reopen if** an eight-GPU node is available and shard-shape timing ranks fixes wrongly in several cases.

**C04'.** Killed on Oracle. Three reviewers derived the same ceiling, and the lead checked it. Perfect shifting beats ejecting by at most 1/((W-1)(1+s)): 6.35% at EP16 and 3.07% at EP32 for a 5% slowdown. At EP16 with a 5% slowdown, ignoring is the better simple choice, and shifting beats it by 4.7%. Attention that cannot move lowers this further. Existing speed-aware placement [L227] is the mechanism. **Reopen if** real incidents are short enough that the cost of ejecting dominates.

**C06'.** Killed by all four. The lead's card had the direction wrong: a weight-read floor plus collectives is a lower bound on step time, so it picks too few GPUs, not too many. With three widths, measuring all is the answer.

**C09'.** Killed on Novelty for average step time. [L677] ran EP16 decode with KV writes on the same network cards over two nodes: 12.2% longer steps with 16 MiB batches, 0.3% with 2 MiB in flight, 0.1% with a separate traffic class. [L700] shows correct priorities beating software pacing. [L707] isolates the traffic on InfiniBand. Left open: p99 per step, expert weight moves, Slingshot. That is a measurement note. The three other reviewers did not find [L677], so their "narrow" does not stand against it.

**C11'.** Three reviewers narrow it, one keeps it. [L686] already ranks layouts from short runs and projects two-node pipelines at 11.6% median error. Left: TP or expert parallelism that spans nodes. Ground truth costs 33 GPU-hours for one pass of 50 settings on eight GPUs. Astra called the card's "no" contradictory. That holds only when the calibration itself is within 5%, but the criterion was unclear either way and is replaced.

## Claims dropped

These were cited by a reviewer but the lead could not open the source, so nothing rests on them: the Neurocomputing 2026 paper on quantization and layouts, EPIC (SIGCOMM 2026), MigMoE (ICPP 2026), "The Power of Migrations in Dynamic Bin Packing" and the Open MPI tuning paper. The arithmetic and sources above are enough without them.
