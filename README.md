# spelunking

Hands-on inference engineering toward a masters-thesis direction: what a decode step costs, and which ideas for
making it cheaper hold up. Most experiments run on a MacBook Air M5 (8-core GPU, 16 GB, fanless) with vLLM 0.31.0 and
the vllm-metal plugin. Some are CPU replays of a scheduler. `colab/` serves a model on a CUDA GPU.

Questions come from the research-gap searches in `research/`, from papers, or from earlier results. Each
experiment changes one thing and records its prediction before the first run.

| Folder | What | Start at |
|---|---|---|
| `experiments/` | the experiments, their raw runs, the ledger, and the plain-language journal | [JOURNAL.md](experiments/JOURNAL.md) for the story, [README.md](experiments/README.md) for the rules |
| `research/` | one R record per research-gap search: source ledger, candidate cards, dossier, decisions | [CATALOG.md](research/CATALOG.md) for topics and lenses, [REPORT.html](research/REPORT.html) for a reading guide to most records, [README.md](research/README.md) for the files |
| `paper/` | the CS 297 review paper on KV cache management, speculative decoding, and GPU underutilization, with its extraction notes and reviews | [main.pdf](paper/main.pdf) |
| `colab/` | sets up a Colab VM that serves a model through vLLM behind a tunnel | [lab.ipynb](colab/lab.ipynb) |
| `.audit/` | implementation and review records for E02 | |

[AGENTS.md](AGENTS.md) holds the glossary. Every document here uses its terms.

## Status

As of 2026-12-27.

### Experiments

| E record | Question | Status |
|---|---|---|
| [E00](experiments/E00-serving-cost/README.md) | What does serving Qwen3-4B 4-bit on this Air cost, and where does step time go? | Done. A 1k prompt, batch 1 step is 24.2 ms: 17.6 weights matmul, 1.5 attention, 5.1 small kernels, 0.03 idle. |
| [E01](experiments/E01-small-batch-step/README.md) | Why does a batch 8 step cost about 87 ms when the parts predict 34? | Planned, nothing run |
| [E02](experiments/E02-preemption-rehit/README.md) | Which request does vLLM preempt, and how much of its KV does the prefix cache recover? | Pilots passed. The main sweep, forecast at 84 hours, has not started. |
| [E04](experiments/E04-prefix-deferral/README.md) | Can a two-tick wait before shared-prefix compression avoid a preemption? | Done, CPU replay. Saved one in 52 of 216 constructed settings, which led to E06. |
| [E05](experiments/E05-metal-page-layout/README.md) | Does the physical order of KV pages change attention time? | Parked. No layout beat the noise threshold. |
| [E06](experiments/E06-prefix-deferral-trace/README.md) | Does E04's wait help on recorded arrivals? | Parked. One preemption saved across 12 capacities on two windows. |
| [E07](experiments/E07-speculative-depth/README.md) | Does the best speculative depth depend on which requests get the deeper drafts? | Three runs recorded, write-up pending |

E03 is reserved for a victim-selection policy that would follow E02.

### Research

| R record | Topic | Outcome |
|---|---|---|
| [R01](research/R01-kv-cache-robustness/dossier.md) | KV cache | Measure first: can a shared KV pool hold a server in a slow, low-hit state? |
| [R03](research/R03-kv-cache-design-space/dossier.md) | KV cache | Measure first: how much of a preemption does the prefix cache already save? Tested by E02. |
| [R04](research/R04-spec-decode-systems-lenses/dossier.md) | Speculative decoding | No surviving candidate |
| [R05](research/R05-spec-decode-resource-lenses/dossier.md) | Speculative decoding | Measure first: does a shared suffix draft cache leak one tenant's outputs to another? |
| [R06](research/R06-spec-decode-ops-lenses/dossier.md) | Speculative decoding | Measure first: does an independent draft model notice a faulty GPU? |
| [R07](research/R07-lab-paper-assumptions/dossier.md) | All four topics | Measure first: what do tokens missing from a draft vocabulary cost on tool calls? |
| [R08](research/R08-spec-decode-paper-gaps/dossier.md) | Speculative decoding | Measure first: can an MTP head draft on top of sparse self-speculation? |
| [R08](research/R08-gpu-util-scale-gaps/dossier.md) | GPU underutilization | Measure first: does splitting one GPU between prefill and decode still win once the disaggregated pool is tuned? |
| [R09](research/R09-gpu-underutilization/dossier.md) | GPU underutilization | No surviving candidate |
| [R09](research/R09-inference-landscape-gaps/dossier.md) | Whole inference landscape | Measure first: what does herding cost when many routers do prefix-aware routing over one cache? |
| [R10](research/R10-kv-lifecycle/dossier.md) | KV cache | Measure first: can a planner predict when lower KV precision hurts a hybrid model? |
| [R11](research/R11-kv-speculation/dossier.md) | KV cache and speculative decoding | Measure first: can a serving team predict when speculation will cost more energy? |
| [R12](research/R12-speculative-decoding/dossier.md) | Speculative decoding | Measure first: how often does discarding a batch's draft feedback, because one request is new, change a decision? |
| [R13](research/R13-gpu-underutilization/dossier.md) | GPU underutilization | Measure first: when does an idle GPU resource cost a completed request? |
| [R14](research/R14-scheduling-batching/dossier.md) | Scheduling and batching | Measure first: when can a public trace tell us which scheduler to use? Blocked on paired real data. |
| [R15](research/R15-disaggregation/dossier.md) | Disaggregated inference | Measure first: can recovering one failed handoff cause another? |
| [R16](research/R16-agentic-reasoning/dossier.md) | Reasoning and agentic workloads | Measure first: can replay tell us how many agents to admit? Blocked on live outcomes and serving hardware. |
| [R17](research/R17-distributed-parallelism/dossier.md) | Distributed parallelism | Measure first: how much could switching GPU layouts ever win on real traffic? |
| [R18](research/R18-distributed-inference/dossier.md) | Distributed inference | Measure first: can lost prefix reuse change the best way to split attention? |

"Measure first" means at least one candidate survived review and needs a cheap test before any commitment. Only R03's has an
experiment so far. R02 was deleted; older notes still cite its candidate C8.

R08 and R09 each name two records, from searches run separately. Cite those by folder name.
REPORT.html leaves out `R08-spec-decode-paper-gaps` and `R09-gpu-underutilization`.

## Engine

The engine for the Metal experiments lives outside this repo, at `~/dev/vllm-lab/`:

| Path | What | Branch |
|---|---|---|
| `vllm-core/` | vLLM engine (scheduler, KV block manager, spec decode) | `lab` off tag `v0.31.0` |
| `vllm-metal/` | Apple GPU plugin (attention kernels, spec decode, KV policy) | `lab` off upstream `main` @ 572322e |
| `.venv/` | Python 3.12, both clones installed editable; `setup.sh` rebuilds it from `requirements.lock` | |

The clone is named `vllm-core`, not `vllm`: a folder named `vllm` in the working directory shadows the installed
package and breaks vLLM's subprocesses. Experiment scripts find the clones through `VLLM_LAB`
(default `~/dev/vllm-lab`) to record their SHAs in every run.

## Environment

```sh
source ~/dev/vllm-lab/.venv/bin/activate
```

vLLM 0.31.0, vllm-metal 0.31.0, MLX 0.32.1, torch 2.13.0. Edits to Python in either clone apply on restart;
edits to `.metal` shaders or `paged_ops.cpp` need `VLLM_METAL_BUILD_FROM_SOURCE=1` on the next start.

## Commands

```sh
python experiments/lab.py check          # lint the filing, from the repo root
python experiments/lab.py new <slug>     # scaffold an experiment
cd ~/dev/vllm-lab/vllm-metal && python tools/check_parity.py --model Qwen/Qwen3-0.6B --top-k 5   # correctness vs mlx_lm
```

`lab.py check` currently reports three problems, all E07 runs missing from its Runs table.
