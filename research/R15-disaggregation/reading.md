# Reading sequence and open doubts

Use the [linked references](references.md) to open sources and the [matrix](matrix.tsv) to check each comparison. Read each pair before taking a headline number at face value.

1. **What can be scheduled?** Orca [L531], the system survey [L546], Sarathi-Serve [L103]. Draw where a prompt can enter and which active requests then wait.
2. **Why two pools?** Splitwise [L101] then DistServe [L102]. Mark the simulated cluster separately from the measured transfer. Trace a single request across the topology.
3. **When does the sign flip?** Beyond the Buzz [L104], the energy comparison [L106] and hybrid serving [L105]. Reconstruct the competing allocations and their service constraints.
4. **Where does state live?** Mooncake [L301], LMCache [L309], TraCT [L304], remote tiers [L303]. Draw lookup, reserve, copy, validate, publish and release. Decide when computing the prefix locally would finish sooner.
5. **What changes with agent sessions?** PPD [L60], Crossflow [L112], DualPath [L302], Rivus [L318] and RampMeter [L34]. Distinguish storage traffic, stage handoff and repeated computation. Check which trace retains tool waits.
6. **How often does the boundary move bytes?** MegaScale-Infer [L201], FastAFD [L202], EAServe [L208], NebulaSD [L205] and PipeLive [L206]. Count crossings per output, including rejected work. Retune the unsplit expert width on paper.
7. **What does a failed transfer mean?** Read the incident [L515], fix [L516], design [L508], code guide [operations](frontier/operations.md), then Breakwater [L41] and LUMEN [L32]. Draw timelines for a missing producer, a delayed router and an admitted decoder with intact renewals.
8. **Try to reject the proposals.** Compare IACC [L542] against MoRI [L513] and the closed pacing PR [L514]. Compare VelServe [L37], AIPerf [L502] and the measurement study [L540]. Identify which output a client actually receives. Finish with [pass 2](pass2/review.md).

Open doubts for discussion, without evidentiary weight. Are there production traces with failed attempts linked to the original deadline? Does a real decoder ever stop making progress long enough for an unrelated decline while still serving local recovery work? Would repairing upstream admission remove the trigger entirely? Which operating team controls both NIC and switch settings?
