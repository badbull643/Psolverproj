# Research handoff — towards G1

The V187 experiment demonstrates that constructing a smaller exact semantic carrier is valuable; it does not demonstrate that a frozen repertoire of proof laws is enough. The next architecture experiment should let the engine construct and compose its own representation transformations and proof obligations, not add a menu of problem categories.

1. Give a typed representation language first-class operations for domain mappings, fibres, multiplicities, factorisations, equality/conservation and bound certificates. Separate immutable semantic checking from heuristic program construction.
2. Search representations and proof programs jointly: alternative encodings/variable elimination, decompositions, recurrence relations, invariants and generalised quotient mappings; keep several live hypotheses rather than choosing a single fixed route.
3. Extract reusable partial proofs from both solved and unsuccessful branches. Reinstantiate only with discharged side conditions; measure transfer against an empty learned store at identical resources.
4. Keep a fallback portfolio available as a research comparator; do not silently use older engines in new general arms. Freeze the checker, inputs and training protocol before evaluation; test on genuinely independent held-out cases if possible.
5. Compare verified coverage, wrong claims, proof cost and scaling on the same instances and track exposure explicitly. Perform matched budget sweeps without equating differently defined work meters.

Success is autonomous, certified construction of new mathematical representations that materially increases broad-case solve rate, not merely fitting known modular patterns or raising time limits.
