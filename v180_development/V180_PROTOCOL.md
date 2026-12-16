# V180 prospective protocol: automatic finite interface discovery

Research question: can exact information-loss witnesses guide automatic
construction of useful cut interfaces, saving work or improving compressed
certified decompositions relative to direct ordered search and simple
interface selection? This advances G1, not G2. Nothing outside the supplied
finite grid is a theorem about the source problem.

Task literal A, B, C predicates on typed finite inputs, no permitted
interface. Strict cut asks for A ⊊ L ⊊ C, B ⊆ C (equivalent to both
A => L and L or B => C). All four new arms check global A/B violation or
|C\\A|<2 as exact finite impossibility. For a candidate interface,
partition actual source rows by feature values. Required fibers contain A,
forbidden fibers contain not-C. A shared required/forbidden fiber has
an explicit source row pair certifying impossibility on that interface.
If disjoint, optional fibers are entirely C\\A. Strictness needs a middle
row included and another excluded; if mandatory/forbidden fibers already
contain middle rows they meet the respective need, otherwise one distinct
optional fiber per unmet need is required. This proves existence of an
arbitrary strict Boolean predicate on the finite image, not a typed
expression. Synthesize the separator on actual, possibly correlated
quotient rows using the V179 ordered search kernel. Check exact primitive
transport/substitution on all original rows, with separate independent
imperative evaluation. Measure fiber count, dimensionality and expanded
operation cost separately (a one-dimensional pair may encode everything).
No learned feature names or persistent catalogue in this isolated test.

Five independent modes, same 24 freshly authored tasks after source freeze:
v179-reference: V179 ordered search on full raw inputs (no global feasibility
precheck, empty catalogue); direct: global check, full raw identity, same
ordered kernel; raw-subsets: all raw coordinate subsets; enumeration:
bounded fair primitive feature pool, inspect singleton extensions of
current interface, greedily refine best invalid if no feasible option;
witness: same feature pool, order and selection but screen an extension if
it fails to separate the parent's explicit collision pair. Screening is
sound for an immediately feasible extension, but greedy path/caps are not
complete. No filtering on strict-only failure. Ranking for invalid:
collision pair count, strict deficit, fiber count, feature cost, dimension,
deterministic index; feasible interfaces by fibers, cost, dimension, index.
Stop at first level with any feasible interface or planning cap/depth,
attempt up to three best eligible with equal remaining search shares.
All non-reference modes charge global row reads, feature vector trials,
partition row/fiber scans, witness tests and V179 separator trial units;
feature primitive-row evaluations separate, all overhead/verification
reflected in CPU/wall, not exact machine cost. V179 reference charges
only its original kernel trial units and hence is not capability-equivalent
for obstruction certificates; conservative comparison for new planning.
Cap 30,000 paid units and 6s internal wall / 12s watchdog; discovery cap
half for subset/constructed modes, reserving rest for separator; feature
pool cost <=2, 96 entries, 1,200 trials, 4-dimensional interface, separator
cost <=5. Four workers, case-major paired launch, observable not identical
CPU time. All modes start empty and independent, cold subprocess;
no fixed target interface or reference given. No direct fallback (to keep
the interface experiment identifiable). Negative contracts scored as
certified obstruction separately from certified cuts; failures unresolved.
Record paired cut wins/losses, compressed cuts and fiber counts on same
solved pairs, transformed feature costs and transport costs, paid,
CPU/wall, interface exclusions (including strict-only), witness screening.
Do not claim that merely using a precomputed Boolean feature as separator
is a higher-level mathematical decomposition. Cohort designed to challenge
linear/nonlinear/Boolean/pair interactions, strictness, higher-arity and
global impossible instances, not independent blind or representative.
Unit exhaustive theorem check on all four-row consistent labels and
three-valued interface maps. Offline every result, trace, recorded witness,
paid counts, and independent transported cut/obstruction checked. Preserve
failures, protocol/code first, then input freeze, no midrun intervention.
Full inherited 80-case/whole-history checks remain separate.
