# R17 reading order

Read the first six for the topic. Then pick the branch for your candidate. Order is for learning, not quality.

## First six

1. [L88] Where replicas and tensor parallelism cross for reasoning workloads. Ask what else changed besides KV room.
2. [L56] The cost of all-reduce in decode, tested by removing it.
3. [L87] The part of a step that never gets faster with more GPUs.
4. [L588] A trace that blamed the wrong cause. Read before trusting any profile.
5. [L141] When splitting attention from experts pays, with a tuned baseline. A model of how to revisit a famous claim.
6. [L228] When balancing experts helps and when it hurts.

## Branches

- **Separate KV pools (C01'''):** [L7] section 6 on fragmentation, [L87], [L231], [L684], [L688], [L341], [L75], [L710], then [L695] for the trace.
- **Changing layout while serving (C02'''):** [L627], [L380], [L3], [L381], [L680] for the bound, [L625], [L103], then [L1] and [L379].
- **Where time goes:** [L58], [L55], [L520] with the correction in `synthesis.md`, [L593].
- **MoE balance:** [L218], [L216], [L562], [L217].
- **Failures and slow ranks:** [L22], [L24], [L471].
- **Pipelines:** [L248], [L249], [L250], [L261], [L258].
- **Planners (C11'''):** [L686], [L717], [L363], [L370], [L367], [L640], [L698].
- **Shared links:** [L677], [L431], [L707], [L689], [L665].
- **Routing with coupled ranks:** [L392], [L391], [L512].
- **Hybrid models:** [L109], [L195], [L401], [L487].
- **Attention and experts apart:** [L141], [L664], [L133].
- **Neighboring fields:** [L471] on tails, [L41] on unequal shares, [L470] on network scheduling.
