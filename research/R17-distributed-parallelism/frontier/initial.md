# Provisional taxonomy (written before the literature sweep)

Written from general knowledge on 2026-12-26 to route the search. It cites nothing and supports no claim. `landscape.md` replaces it.

1. **Split one forward pass**: tensor, vocabulary, attention, sequence, context parallelism. Pays collectives every layer.
2. **Split the layers**: pipeline parallelism. Pays bubbles and needs enough concurrent batches.
3. **Split the experts**: expert parallelism. Pays all-to-all and load skew.
4. **Do not split**: replicas and data parallelism. Pays duplicate weights and a divided KV cache.
5. **Choose**: search, performance models, separate choices for prefill and decode.
6. **Change**: reshard, migrate, scale out, recover from failures.
7. **Move bytes**: collectives, overlap, compression, avoidance, topology.
8. **Unequal parts**: mixed GPUs, CPU plus GPU, commodity and wide-area networks.
9. **Serve many**: routing, distributed KV cache, multi-model, fragmentation.
10. **Measure**: scaling efficiency, loss attribution, limits, reproducibility.
