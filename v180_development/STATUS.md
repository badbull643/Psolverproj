# V180 — automatic finite cut-interface discovery and witness-guided refinement

**Disposition: positive constructive interface discovery and sound finite
exclusions; mixed economic/capability result. Research checkpoint only.**
Witness-guided and unguided constructed-interface arms each 16/20 strict
cuts, four certified impossible contracts; raw-subsets 17/20; direct and
V179 reference 16/20. Witness arm produced compressed interfaces for every
one of its 16 successes, including 13 with constructed features. 120 cold
records independently replayed; 44 unit tests before freeze and after run.
No G2, blind, default promotion, external novelty or universal solver claim.

Parent V179 408f43cd20489c49a93e65c1ef147a7fcd39b02a preserved. Source/
protocol freeze a8cfe5327464e22b6c7b8df9fc6a1007b9e94bee; cases authored
after freeze and committed 516d347fb6cc0e94529794425cf4d7d3a4e9f645.
All 161 expected remote blob identities matched prior to runs; local
source and input checksum manifests before/after match. No process failures,
watchdogs, harness changes or refreeze. V179 exposed in-process pilot on
14/15 (original supplied interface removed) kept separately; no scoring.
Assistant-authored designed formal cohort, no independent hidden curator.
No target cut, allowable interface, answer or algorithm fed to child.

## Necessary-information theorem (finite)

Let U be the original finite product grid, A,B,C subsets of U. Strict cut
A proper subset L proper subset C with B subset C is possible as an
arbitrary truth set iff A subset C, B subset C and |C minus A| >= 2.
Any A-row or B-row outside C is a finite obstruction; strict gap <2 is
also an exact obstruction. These do not concern unobserved rows.

Let u:U -> V be an interface, partition U into nonempty fibers. L must
be a union of fibers. Mandatory fibers meet A; forbidden fibers meet
U minus C. If a mandatory and forbidden fiber coincide, exhibit a pair
s,t with s in A, t outside C, u(s)=u(t). Any predicate on u has the same
truth there, contradiction. Conversely if these sets of fibers do not
overlap, their mandatory union is L_min and complement of forbidden
union is L_max; every intermediate union satisfying the two implications
is between them. The remaining optional fibers consist entirely of
middle rows C minus A.

For strictness define e=1 if a mandatory fiber contains a middle row,
r=1 if a forbidden fiber contains a middle row, and k=#optional fibers.
If no collision, strictness is possible iff k >= (1-e)+(1-r). Necessity:
each unmet strictness condition needs a distinct optional fiber, one
included and the other excluded. Sufficiency: assign such fibers those
values, arbitrary assignment of others; mandatory/forbidden as required.
A strictness deficit certifies insufficiency even without a collision.
This is exact existence of an abstract finite truth function, not its
expressibility or searchability in the grammar. Exhaustive unit check
over 33 consistent A/C labelings with >=2 middle rows times 81 maps
to three possible interface values, 2,673 combinations, vs exhaustive
Boolean truth functions; other global obstruction checks separate.

For a collision s,t, an immediately feasible refined interface (u,f)
must separate s,t through f. Any extension with f(s)=f(t) is impossible
at that step. A multifeature refinement must contain at least one feature
separating the pair; greedy search does not prove completeness. Refining
the partition preserves feasibility of an already available arbitrary
truth function but may alter expression-search economics. No novelty
claim for finite partitions/relational separation.

## Engine change and provenance

Daniel's necessary-information, obstruction-guided construction, naming
and higher-level representation research drives the question. Assistant
supplied typed feature enumerator, fiber theorem, finite witness filter,
greedy selection/limits, experimental harness, and literal A/B/C contracts.
Engine searched the features and separator expressions and transported
the latter by primitive substitution. It does not learn the planning
policy or add feature names persistently in this isolated experiment.

New psolve/interface_search.py, option in psolve.run CLI; V179 ordered
kernel accepts internal actual quotient row tuples plus row admissibility
and whole-cut strictness callbacks. No external executable callbacks and
no synthetic Cartesian products of correlated feature outputs. V179
ordinary formal routes remain unchanged. Verifier checks feature types,
fiber facts, separator type, exact primitive substitution, full original
row implications/strictness and cost/identity. Direct reference retains
original V179 ordered search over all raw coordinates with empty catalogue.
No domain routing or new mathematical elementary operations. The global
prescreen is a supplied theorem, not autonomously proved by engine.

## Frozen 24-task results

20 contracts admit an abstract strict finite cut, four globally impossible.
Trial cap 30k, six-second internal wall, 12s watchdog, four workers in
case-major order. Cost proxy conservatively charges feature vector
evaluations and each partition row/fiber scan, witness test, global row
scan, and kernel search trial. V179 reference charges only original
kernel trial units (no prescreen/partition), hence global impossibility
comparison not capability-equivalent; new planning is charged
conservatively. CPU and wall measured, no equal CPU-time budget claim.
Ranking/scoring, feature primitive-row work and validation separately
observable in records, not exact amortized primitive machine cost.

| Arm | Cuts /20 | Global impossible /4 | Compressed cuts | Transformed-feature cuts | Paid | CPU s |
|---|---:|---:|---:|---:|---:|---:|
| V179 reference |16|0|0|0|256758|13.979|
| Direct |16|4|0|0|139858|11.815|
| Raw-subsets |17|4|11|0|112253|10.115|
| Enumeration |16|4|16|13|203598|13.073|
| Witness |16|4|16|13|187368|12.452|

A compressed interface means fewer distinct image values than original
rows, not merely fewer coordinates; e.g. a pair of two independent
coordinates may preserve the same information. Direct/reference explicitly
use all raw coordinates, even if their eventual separator ignores some.
Do not infer minimal information cost from their identity interface.
All four new arms certify each global obstruction in aggregate 33 paid
units, vs original reference unresolved at four 30k caps. This is
finite exact impossibility (two explicit violating rows, strict gaps one
and zero), not an unsatisfiability label assigned to other timeouts.

Witness vs enumeration: exact same 16 certificates, including features,
transported separators and all 109 total fibers on successes. Checked
1,261 interfaces vs 2,202 (42.7% fewer), 1,029 independently replayed
one-step witness exclusions, 878 vs 1,842 detected insufficient
interfaces (701/1665 collisions, 177/177 strict deficits). Paid
187,368 vs 203,598 (7.97% lower). On same 16 successes, paid 67,335 vs
98,565 (31.69% lower). On unresolved case 14, witness reached feasible
interfaces then spent remaining separator budget, whereas enumeration
stopped planning at 15k with none; no certified cut. More work can be
useful even without a solved case. No reliable runtime superiority claim.
Strict-only failure is validated, but planner does not use a specialized
strictness refinement witness.

Raw-subsets remains best aggregate paid/capability arm. Witness vs
raw-subsets gains case 13, loses 15 and 17. On 15 shared solved cases
fiber totals 229 -> 87 (62.0% reduction), paid 13,410 -> 56,389, and
expanded separator operation costs 29 -> 34. Thus compressed information
does not by itself buy a cheaper overall solution. Witness vs direct
gains 11 and 13, loses 15 and 17; on 14 shared successes fiber totals
525 -> 81, paid 11,636 -> 53,626, expanded costs 24 -> 29.
Do not sum across differing solved subsets to claim broad improvement.

Examples (finite grids):
- 01 raw 75 rows, best raw subset 25 fibers; engine constructs u=x+y
  (13 fibers) and separator u>0, primitive-expanded cost 2.
- 03 constructs u=x*y (11 fibers vs raw subset 25) and separator u>0.
- 02 discovers a two-fiber Boolean comparison and negates it; this is
  essentially a direct discovered predicate, not a multilevel decomposition.
- 13 three-way total: both direct and raw-subset unresolved at 30k.
  Witness-led refinement finds (x+y, x<z), 22 fibers from 75 source rows;
  derived separator is x+y > (0 if x<z else 1), 4 expanded primitives,
  10,946 paid vs enumeration 16,378. This uses actual finite domains;
  it is NOT the general three-variable sum predicate.
- 17 source A=(x=0), C=(x=0 or x=1), B=(x=1). First-coordinate-only
  interface has no collision but one optional middle fiber, requiring
  two; strict deficit 1. Raw-subsets refines to both coordinates and
  certifies at 6,644 paid. Constructed arms select packed/tighter pair
  features with feasible abstract truth functions but fail under assigned
  separator budgets. Their first-choice ranking prioritizes fiber count
  over ease of representation in separator grammar.
- 15 both direct/subset certify, but constructed arms choose packed
  coordinates and threshold sign abstractions. Exact feasibility does
  not provide cheaply expressible separator; insufficient proof search.
- 05 and 14 no primary solution. 14 witness finds feasible interface
  unseen by bounded enumeration, but no concrete cut at main cap.

## Audit and separate post-hoc diagnostics (not primary scores)

120 records returned and independently replayed via imperative evaluator:
all primitive feature bodies, every recorded interface fact and collision
pair, all 1,029 skips, costs/digest, actual quotient vs expanded original
cut evaluations, all global obstructions; 3,126 successful cut-row
checks summed across five arms (612+612+642+630+630). 44 scoped tests
including former V179/V178 tests pass before/after. Proof that arbitrary
truth-set existence follows from exact finite fiber partition is a supplied
mathematical principle, not an unrestricted theorem about problems.

Posthoc diagnostics; no source/inputs changed, no primary rerun:
- Expanded integer grid [-5,-2,0,1,5], pair grid Cartesian product, same
  Boolean values, independently evaluated original two implications.
  Witness/enumeration identical: 5/16 cuts have violations, 49/1766
  checked rows; raw-subsets 6/17, 33/1791; V179 reference 6/16,
  33/1666. Different cohorts and row counts; do not compare as
  generalization benchmark. Case 13 has 10/125 violations; e.g.
  (-5,5,5) satisfies A but the discovered L is false. This illustrates
  finite overfit and need for proof/contract refinement, not a primary
  correctness failure.
- Only the first selected interface from failed witness cases (no
  feature re-ranking or acquisition), separator-only 150k cap/6s.
  05 unresolved at 45,516 (cost limit), 14 unresolved 150k cap,
  15 certified 25,207, 17 certified 8,818. Case 17's larger cap changes
  V179 probe allocation/order, so 8,818 is less than its original
  per-interface capped allowance; cannot call this merely extra budget.
  Both extra cuts independently verified by inherited full transport;
  exploratory, not re-scored. Full logs/certificates retained.

## V181 recommendation

Advance the underlying idea, not the particular greedy policy. Jointly
reason about information sufficiency and the cost of realizing a
separator: an arbitrary interface truth function is not necessarily
cheap to express. Instead of stopping at first feasible depth and
choosing only smallest fibers, maintain verified candidate interfaces
and allocate budget between direct, raw subset and constructed routes,
using charged low-cost expression probes and exact obstruction/cost
evidence. A cut expression that actually works adds a reusable named
object; a valid-but-unexpressed interface should motivate new operations
or a different representation, not be treated as solved. Investigate
strictness witnesses and symbolic/extended-domain counterexample
refinement as independent next mechanisms. Preserve all failures and
compare against matched adaptive direct budgets. Do not simply preload
known solutions, specialize to exposed cases, or interpret finite
external checks as symbolic proofs.

## NOT IMPLEMENTED
- General symbolic/unbounded cut discovery; all source inputs finite.
  Extended checks post hoc, no counterexample refinement or general proof.
- Complete interface search, arbitrary transports or representation
  invariants; current greedy feature grammar and hard caps not complete.
- Strictness-specific candidate selection; only exact strict-deficit check.
- Budget-adaptive joint interface/goal construction, cheap separator
  lower-bound certificate, learned scheduling/control or permanent naming
  and activation of interface objects.
- Cross-domain natural-language formalization, broad theorem synthesis,
  recursive/variable-length algorithms, or all solver routes unified.
- Blind external evaluation, weak-reasoner amplification G2, trained
  attribution comparison, unrestricted complexity or originality claim.
- Whole-repository tools/verify.py and inherited 80-formal-case regression
  still outstanding; no merge/default promotion.
