# Lead checks on pass 1

The lead opened the source behind every kill. The reviewers' own notes are in R1 to R4 and are unchanged, so read these corrections with them.

| Card | Reviewer claim | What the lead found |
|---|---|---|
| C05 | OpWeave compares per-layer-type layouts with one group running everything on hybrid models | Holds. Section 7.2: up to 1.76 times cheaper on Qwen3-Next-80B-A3B and 1.78 times on Gemma-3-27B, on H100. The baseline there is "the best feasible baseline", which can be colocated or split serving. |
| C05 | At most 1.9 to 2.6% is left inside one group | Arithmetic from an assumed 18 to 25 microseconds per all-reduce. Not measured. The kill rests on OpWeave. The bound supports it. |
| C07 | The all-idle skip is already done in vLLM PR 76088 | The PR is open, not merged. The kill rests on correctness and on the 1.45% bound, which the lead recomputed. |
| C10 | A perfect oracle saves 2.2 to 4.85% of busiest-rank expert reads | The reviewer left no script. `tools/bounds.py` repeats the calculation on synthetic routes and gives 2.4 to 5.0%. On a model with a single layer it gives 15.7%, so summing over many layers is what removes the gain. |
| C13 | Already compared on vLLM 0.29.0 over RoCEv2 and TCP. Speculation bugs fixed | Holds. PRs 46994, 66177 and 66063 all show Merged. |
| C14 | Failures do not change the best width | Holds at published failure rates. The lead recomputed the availability table. |
| C16 | AFD-Ledger answers the question | Holds for the modelled question. AFD-Ledger is an analytical provisioning system. MegaScale-Infer measured mixed GPUs, but not against tuned wide EP. A physical measurement against tuned wide EP is still missing, and we have no path to that hardware. |
| C18 | Bytes rule it out | Holds. The lead recomputed the crossover at 12,288 to 65,536 tokens per GPU per step. |
| C09 | StarInfer tested only 256 MiB fixed chunks | Holds, page 24. Smaller chunks lose bandwidth to per-chunk CPU cost, so small chunks are not a free baseline. |
