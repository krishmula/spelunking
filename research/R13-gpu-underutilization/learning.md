# Reading order

Use [references](references.md) for source links and the [matrix](matrix.tsv) to check units before carrying a result forward.

1. **What does a device counter mean?** [L611][L619][L127]. Draw a step budget and explain how a GPU can be busy with low arithmetic throughput.
2. **What work can a request share?** [L601][L2][L3][L4]. Trace a prompt from first allocation through last token, including a mixed step and a cross-device handoff.
3. **Why does shape matter?** [L101][L103][L105][L106][L915]. Draw one partial wave. Distinguish more time from fewer useful operations per second.
4. **Where is the next dependency?** [L30][L128][L137][L201][L27][L31]. Locate the last required rank before diagnosing a slow link. Inspect [L241] for a counterexample to maximizing overlap.
5. **When can the fleet borrow?** [L301][L303][L141][L307]. Identify exactly what must be returned and by when. Read [L901] for the difference between a live peer and a useful credit limit.
6. **What makes a comparison credible?** [L518][L501][L521][L801]. Explain what is lost by replacing token identities with random tokens and by starting a clock at admission.
7. **Before C1.** Read [L3] §4.3, [L6] Algorithm 1 and calibration, [L910] §4.3, [L7] Apps K–L and [L919] §§3–5. Compare their definitions of an acceptable gap. Inspect [L52][L904] before deciding which kernel choices to hold fixed.

Open questions to retain as questions. Does the deployed runtime actually smooth the measured curve? How many legal sizes does it see at the decision boundary? Does a larger feasible chunk delay someone later? Which result survives a new kernel release? These notes establish no performance claim.
