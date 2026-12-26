# Learning notes and open doubts

1. Read [L101] beside [L120]. Draw a rejection at the second position and mark which random choices, processor state and KV survive. Why does preserving marginal task accuracy say little about the conditional sampling law?
2. Compare [L203] and [L304]. Hold batch fixed and lengthen only the history. Which device reads grow? Then allow more requests to fit and repeat the reasoning.
3. Compare [L3] Fig 6 with [L351] Table 8. If two configurations have equal tokens per joule while busy, can finishing sooner still cost more over a fixed service horizon? Separate energy during idle from energy to resume.
4. Read [L1] Fig 5 and [L2] Table 8. Mark the edit time, first available stale KV, exact KV arrival and first legal commit. What changes when the edit is delayed? A larger prompt can change both the answer and available memory.
5. Before implementation, resolve three unknowns. Can the allocator and power counters be observed together? Can original agent observations be reconstructed without leakage? Do the most recent public changes already supply the strongest baseline? None is assumed here.
