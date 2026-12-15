# V178 — Verified growing grammar and cut construction

**Result:** 15/20 certified with full grammar growth and cut construction versus
8/20 each with a fixed grammar and naming-only control; 14/20 with growth and
cuts withheld. Seven paired gains and no paired losses versus fixed, on a
designed sequential curriculum. Of 17 satisfiable tasks, full V178 solves 15.
Three deliberately impossible/unrelated contracts yield no certified answer.
These are bounded formal-contract results, not general mathematical autonomy.

## What changed
A single persistent typed catalogue holds expression definitions and proof
procedures. The public psolve.run entry accepts formal JSON contracts alongside
the unchanged legacy .py and .txt routes. On successful search the engine names
abstracted expressions/subexpressions and inherited exact proof procedures,
checks their primitive expansions, and can activate them as new search
productions. Names are content-derived; no problem discipline labels, prior
algorithm bodies, target programs or reference answers supplied. Expression
search uses 16 supplied typed operations (derived from inherited terms), a
supplied finite bottom-up enumerator, supplied semantic-signature dedup and
explicit integer/Boolean/pair types. The proof grammar is the existing
structural search and exact kernel. Both share catalogue and promotion/use
policy, but **the expression and proof search mechanisms remain distinct**
and the inherited V177 routes do not yet consume this new catalogue. This is
not a fully unified universal grammar for every inherited engine route.
Formal inputs include variable types, finite value sets and correctness
predicates, or symbolic premises and target; no natural-language task.

## Controlled experiment
Protocol and engine source frozen before primary inputs; pilot retained
separately, not scored. Twenty tasks in identical order, four arms, cold
subprocesses, each arm starts with empty catalogue and sees only its own
previous catalogue plus current contract. 30k trials, max production cost 5,
6s internal wall budget, exact symbolic depth 2 with 4096 states, 12s watchdog.
No process errors in the 80 runs. Independently replayed actual certificates,
source task binding, invocation path, primitive expansion, catalogue before/
after and promotion. An independently written imperative evaluator and
reference conditions check each successful finite certificate on its supplied
grid. The proof kernel is replayed, not independently reimplemented.

| Arm | Certified /20 | Transfer /11 | Named calls in success | Final names | Candidate trials | CPU s |
|---|---:|---:|---:|---:|---:|---:|
| Fixed, cut available | 8 | 2 | 0 | 0 | 267450 | 9.46 |
| Name only, cut available | 8 | 2 | 0 | 8 | 267450 | 12.02 |
| Grow, cut withheld | 14 | 9 | 9 | 13 | 135212 | 9.99 |
| Grow + cut (default) | 15 | 9 | 11 | 14 (10 expression + 4 proof) | 160903 | 12.26 |

The cut-withheld arm is a constructor ablation, not a capability-equivalent
comparison for cut-specific tasks. Fixed and name both have cut enabled.
Full vs fixed trial reduction 39.8%, total CPU higher by 2.80s; no overall
wall-clock speedup claimed. Wall totals 9.721/12.232/10.212/12.458s
respectively, including cold process startup and concurrent execution.

### Paired results and interpretation
| ID | Contract | Fixed | Name | Grow | Full |
|---|---|---|---|---|---|
|01|lower of two|yes|yes|yes|yes|
|02|upper of two|yes|yes|yes|yes|
|03|absolute displacement|yes|yes|yes|yes|
|04|cut eliminates third variable|yes|yes|withheld|yes|
|05|lower of three|no|no|yes|yes|
|06|upper of three|no|no|yes|yes|
|07|positive combined quantity|yes|yes|yes|yes|
|08|largest magnitude|no|no|yes|yes|
|09|lower pair endpoint|yes|yes|yes|yes|
|10|two-element ordering design|no|no|no|no|
|11|bounded/clamped quantity|no|no|yes|yes|
|12|independent addition|yes|yes|yes|yes|
|13|extract named conjunct|yes|yes|yes|yes|
|14|derive equality|no|no|yes|yes|
|15|derive set membership|no|no|yes|yes|
|16|derive unbounded universal fact|no|no|yes|yes|
|17|unrelated symbolic claim|no|no|no|no|
|18|impossible cut|no|no|withheld|no|
|19|contradictory value contract|no|no|no|no|
|20|pair endpoint threshold decision|no|no|no|no|

The discovered min/max operations (not supplied algorithms) are conditionals
with a comparison. Full V178 solves three-value min in 432 trials and max in
1524, while fixed exhausts 30k candidates on both. The two independent
operations combine to clamp in 1047 trials (fixed candidate cap); magnitude
requires 28620 trials. A named two-step proof procedure (unname and conjunct)
learned from inequality transfers to equality, set membership and an
unbounded universally quantified fact. Actual primitive proof lengths
4/6/8 versus two named search steps in each. Fixed grammar solves them at
depth 4/6/8 in post-test diagnostic: compression, not new logical power.

### Cut
Given finite x,y,z in [-2,2], A=(x>=1 and y>=1 and z>=1),
B=(x+y=0), C=(x+y>=0), and permitted intermediate interface (x,y), full
engine autonomously finds L=(0<min(x,y)) using its earlier learned min.
Checks A=>L and (L or B)=>C on every one of 125 rows, with strict intermediate
inclusions. Fixed finds different L=(0<x+y). Full names its L object and
later actually calls it as L(1,x+y) to meet the positive-sum contract; the
no-cut growing arm needs 8703 trials vs full's 1588. Fixed solves in 688
trials, so the cut aided the growing arm, not improved on fixed's trial count.
This is cut construction on an explicit sequent interface, not yet automatic
discovery of partitions, transformation maps or arbitrary symbolic cuts.
In a sequent with this pattern, BOTH A=>L and (L or B)=>C are obligations;
A=>L alone does not imply the latter.

### Limits and failures
- Task 10 and 20 are representable: post-test manual witnesses in
  diagnostics/manual_witnesses.json, checked on their grids, cost 3 and 4
  named productions (5 and 7 expanded primitive ops). These witnesses were
  not provided to the engine and do not count as solves. At 300k trials,
  both fixed and growth still exhaust candidate cap; named-call branch
  explosion (274539/276002 call trials in full) is the blocker, not inability
  to represent either construction. Fixed also cannot find three-value
  extrema or clamp at 300k trials. Negative cases have no certified answer,
  not complete unsatisfiability proofs. Symbolic negative stops at depth cap.
- Independent addition needs 9 trials fixed vs 514 full. Global activation
  introduces search overhead. Grammar growth alone is insufficient.
- Finite contract correctness is not an arbitrary-input theorem. Diagnostic
  extended grids on successful outputs: fixed and name each 9 discrepancies
  in 595 checks (task 09; finite coincidence uses sign of second component
  rather than ordering); grow 0/1050; full 0/1393. Different success cohorts,
  so do not compare these as generalization rates. Full's corresponding pair
  construction min(first,second) succeeds on all 49 external pairs; fixed 40/49.
  No non-finite theorem inferred from these checks. The catalogue's
  expression definition is exact expansion on typed inputs, while full
  correctness of the source contract is only established on its grid.
- The curriculum was designed to assess reuse; not random or adversarial
  broad benchmark. The proof depth cap deliberately exposes compression.
  No arbitrary real-valued reasoning, loops, recursion, variable-length
  sorting, graph reductions or arbitrary symbolic subproblem construction
  implemented in the new path. Some separate inherited facilities remain.
- The interpreter, types, search, costs, proof rules and naming procedure
  were supplied. The learned bodies and selected compositions were searched.
  Promotion trusts only replayable definitions/steps; it does not certify a
  prospective name as universally satisfying the training property.

## Regression
All 33 inherited/new unit tests pass. Old formal suite V177 67/80 exact
(65 certified); V178 primary 66/80 exact (64 certified), one lost D3 with
external watchdog, no wrong exact answers and no other changes. Fresh
isolated D3 comparison (both versions, budgets 6 and 15s) recovers certified
43 in all four runs. Primary result unchanged, so 66/80 is the measured
regression score and the loss is not a reproducible semantic regression.
Only growth.py added, run.py changed; old solver path identical. This
does not establish speed equivalence of inherited routes.

## Next
V179: make subgoal construction and search control generic, not a rule
for sorting or named disciplines. Search backward from typed output and
contract obligations; synthesize intermediate interfaces, reuse and prioritize
names on applicability/estimated cost; retain checked progress, avoid
unconditional macro expansion, compare with activation ablations at equal
budgets. Re-run failed 10/20 as diagnostics and use frozen new problem cohort
with structurally different tasks. Add stronger property proofs or counterexample
refinement; eventually bridge the new catalogue to inherited solver grammar.
