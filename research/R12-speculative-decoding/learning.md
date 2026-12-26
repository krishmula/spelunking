# Before interpreting a trial

- Work one rejection by hand. Distinguish a proposal never made, one made but never verified, a first rejection, later censored positions and tokens verified but clipped by a stop rule. See [L57][L59][L2].
- Draw a trace of three batches. Start with no history, then insert one newcomer, then revisit the same budget after the traffic changes. Identify which observations update an exact key, which update the fallback and which cannot change either [L14][L228]. Check the direction of selection bias, which need not favor deep drafting.
- Draw two timelines with identical average arrivals. One clusters replacements, one staggers them. Mark prefill, issue, kernel, acceptance, release and client clocks. Explain how equal mean throughput can hide different deadline failures.
- Open questions. Do real arrivals and text predictability covary? Are paired counterfactual labels recoverable from public profiles? How often do engines coalesce newcomers? Is the active budget constrained by memory before feedback can matter? Can output stopping remove apparent length inflation? Do both migrations actually traverse the same link?
- Read [the route](landscape.md#reading-route), [the counterexamples](synthesis.md) and [the review](pass2/review.md) before interpreting any speed ratio. These are learning prompts, not observed outcomes.
