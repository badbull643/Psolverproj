# Continue from V179

Read STATUS.md, V179_PROTOCOL.md, HARDCODED.md, MONITOR_REFREEZE.md,
summary.json, diagnostic_summary.json and archive_index.json. This branch
is experimental only. Original source freeze 7c55393; fresh input freeze
7db8e77; measured harness-only refreeze 457e3c1. Engine unchanged across
refreeze. 39 tests, 120 primary and 12 diagnostic records replayed.

V179 root-directed ordered/obligation both 16/24 vs 13/24 global,
fixed and naming. Both solve exposed cases 10 (30k) and 20 (300k);
case 20 still unresolved at 30k. Projection decreased candidate and
primitive-row evaluations but increased paid units vs ordered and produced
exactly the same final catalogue. No independent projection benefit in
certified capability. Baseline root ordering is the stronger paid-budget
control. No timing superiority claim; five arms and four threads mean
different CPU contention. Not a blind/G2 result or default promotion.

V180 proposed: automatic candidate cut interfaces and exact necessary
information witnesses. In finite model A or B => C, first check B ⊆ C.
For a proposed interface u, if a row satisfying A and another row
violating C share u, no Boolean predicate on u can satisfy both cut
implications. Derive and verify that obstruction, refine the interface
using typed operations or transport, then search for separator, checking
both implications and strictness. Measure refinement/discovery plus
verification costs against direct bounded search, simple direct interface
choices, and ordered/obligation V179 controls. A feasible abstract
interface is not proof of representability in the grammar, and finite
rows are not a universal theorem. Keep V179 source immutable; freeze
V180 before its fresh input cohort. Do not embed per-task algorithms.
Full legacy 80-case and whole-repository verification remain outstanding.
