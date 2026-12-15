# After V180

Read STATUS.md, V180_PROTOCOL.md, HARDCODED.md, summary.json, posthoc
diagnostics, archive_index.json. Parent V179 408f43c. V180 source/protocol
freeze a8cfe53; input freeze 516d347. No primary refreeze or errors.
44 unit tests before/after; 120 records independently replayed. Primary
16/20 witness/enum, 17/20 raw-subsets, 16/20 direct/V179 ordered; all
four new arms certify 4 exact finite global obstructions. Witness and
enum identical 16 cuts; witness 1,029 necessary one-step exclusions,
1,261 vs 2,202 partition checks, paid 187,368 vs 203,598. On 15
common raw-subset solves, fiber totals 229->87 but paid 13,410->56,389
and expanded cost 29->34. Witness gains 13, loses 15/17. 5/16 witness
cuts violate extended-grid conditions (post hoc); 13 overfits finite
domain. No symbolic proof, blind test, G2 or default promotion.

V181 question: can necessary-information certificates guide *cheaply
realizable* representations, rather than merely abstractly feasible
ones? Investigate joint allocation between interface acquisition,
concrete separator attempts, and direct ordered search; use checked
probes and preserve alternative interfaces, especially raw/direct.
Compare paid-work and solution quality against equally budgeted raw or
direct controls, not just compression. Consider strictness-specific
refinement certificates (need separate middle fibers), and bounded
counterexample refinement with separate generalization checks; never
assert universal correctness from finite sampling. The richer grammar
should eventually name/reuse validated transports without blindly
activating all objects. No problem-specific target algorithms.
Freeze before fresh cases; archive full raw traces and negatives.
Full history verification and old 80-case regression outstanding.
