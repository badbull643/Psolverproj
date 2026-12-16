# V179 — obligation-directed root search and relational backward filtering

**Disposition: positive bounded search scheduling; mixed/negative incremental
projection economics. Opt-in research checkpoint, not a new default solver.**
16/24 each for ordered and obligation arms versus 13/24 for global,
fixed and naming-only. All 132 records replayed (120 primary, 12 exposed
diagnostics); 39 scoped tests pass. No G2, blind, universal, or external
novelty claim.

Parent V178 handoff 0c59fe577e36ddd057ff8d2438cf998c1e36d3ce. V178 raw archive
reconstructed from seven Git blobs, SHA-256
8baee3297efa5f121a80ce1011b897d457747a81dba08675cfb59b372b4fcf40;
all 1,491 entries checked. Original remote V179 source/protocol freeze
7c55393e863798a635bdeef567f1074ae70e553f; 24 fresh authored inputs frozen
7db8e77c1bd9e050e774b9148f6302f47a1ce08d; measured monitor-only refreeze
457e3c1b9c0e76c194da192a8f3aee62f7854982. All 169 expected remote blob
identities matched local after refreeze. Original monitor forgot to repeat
wait4 WNOHANG, so four first-case process records incorrectly marked
watchdog despite exit zero. Entire first attempt aborted, files preserved
in aborted_monitor_attempt. Fixed monitor and watchdog handling only;
all source and cases unchanged. All five arms restarted empty. First-case
outputs exposed before refreeze; not blind. See MONITOR_REFREEZE.md.

## Mechanism and finite theorem

Daniel's necessary-information, elementary operations, certified failure,
abstraction/naming, self-application and always-available operation ideas
motivate the work. Assistant supplied the typed root-probe scheduler,
relational projection algorithm, caps, experiment harness and literals;
engine constructed the actual successful expression bodies and named
procedures. No solver-specific target code, sorting method or named
discipline classification supplied. G1 only. V178 primitives, checker,
catalogue and legacy dispatch unchanged except JSON CLI modes.

For a fixed root production f, literal per-row contract P_i, and existing
operand pools E_j, define D_ij = {e(i): e in E_j}. Consider relation
R_i = {(v_1,...,v_m) in product_j D_ij : P_i(f(v_1,...,v_m))}.
If an application f(e_1,...,e_m) meets the contract, for every projected
row i its value tuple is in R_i. Hence each e_j(i) belongs to marginal
projection pi_j(R_i). Removing an operand whose value is outside that
projection cannot remove any satisfying application in the original pools.
The same argument applies after successive sound filters. Empty projected
domain certifies failure only for that production and those pools on that
row. The converse is false: marginal support ignores cross-operand and
cross-row correlations. It is not a certificate of overall infeasibility.
For cuts, row implications are necessary and strict inclusions are checked
globally. This finite support argument is standard relational filtering;
not an originality claim. The solver checks entire actual expanded
construction against the literal contract before promotion.

Bounded probes consider output-compatible roots with already-materialized
children of potentially different costs and may jump ahead of the next full
forward layer. Ordered is an ablation with identical root scheduling but
no support projection. Functions are still generated forward and no
permanent macro withholding or recursive backward subproblem solver is
implemented. Proof machinery is unchanged; all proofs replay in the
inherited kernel.

## Frozen primary results (24 contracts, five independent sequential arms)

| Arm | Certified | Transfer / 13 | Full candidate evals | Paid trials | Primitive-row evals | CPU s |
|---|---:|---:|---:|---:|---:|---:|
| Fixed | 13 | 7 | 324094 | 324094 | 7497433 | 14.140 |
| Naming-only | 13 | 7 | 324094 | 324094 | 7497433 | 16.783 |
| Global | 13 | 7 | 294927 | 294927 | 16595266 | 13.342 |
| Ordered | 16 | 9 | 208123 | 208123 | 13639809 | 18.170 |
| Obligation | 16 | 9 | 199531 | 213538 | 13270778 | 9.733 |

24 authored cases, three impossible/unrelated negative controls, no
certified answer on any negative. Four active workers for five sequential
arms means obligation started later, under different contention; CPU/wall
are observations, not hard matched CPU budgets. No runtime speedup claim.
Paid units include candidate evaluations, each projection tuple and scan;
primitive-row and contract checks separate; memory, ordering, validation
and promotion time included in elapsed not charged per operation. No
process failures or watchdogs after refreeze. Exact finite-grid checking,
not correctness over arbitrary integers/reals. Independent imperative
expression and literal predicate evaluator, unique reference outputs
where available: 947 row checks across primary successes. Symbolic proof
kernel replayed, not independently reimplemented. All before/after
catalogues, source binding, invocation and paid accounting checked.

Ordered and obligation both gain cases 04,12,17 versus global (no losses).
Versus fixed/naming they gain 04,06,12 (no losses). 04 (pair of total and
difference) is found with 639/871 paid vs 30k unsuccessful global, and
its named construction transfers on 12 through pair projections (238/265
paid vs 30k global); 17 reused that pair object inside a threshold
comparison, at 20,586/20,923 paid. Its 3 production steps expand to 9
primitive operations vs fixed's 4: compression does not imply execution
efficiency. Both guided arms produce byte-identical final catalogues of 14 named entries by case 24;
global 11, naming 13. No additional solves from relation projection.
Projection completes 310 times, rejects 1,802 operand vectors, 4,451
scalar relation tuples and 9,556 scanned operand entries; reduces full
evaluations by 8,592 (4.13%), primitive-row evaluations by 369,031 (2.71%)
relative to ordered, but increases paid units by 5,415 (2.60%).
All primary results retain negatives and unresolved, including pair
conditional reversal, closest-magnitude endpoint, combined magnitudes,
four-input equal totals and deeper symbolic proof.
The curriculum is intentionally designed for reuse, typed expression
construction, cuts and symbolic proof; not representative or externally
held-out. No universal unsatisfiability conclusion from unresolved cases.

## Exposed diagnostics, exact original V178 pre-case catalogues

| Case/cap | Global | Ordered | Obligation |
|---|---|---|---|
| 10 / 30k | unresolved 30000 | certified 1089 | certified 1450 |
| 20 / 30k | unresolved 30000 | unresolved 30000 | unresolved 30000 |
| 10 / 300k | unresolved 274280 (wall cap) | certified 1089 | certified 1450 |
| 20 / 300k | unresolved 300000 | certified 33018 | certified 37674 |

All paid, separate from primary. Case 10 constructed 3 search productions,
5 expanded primitives; case 20 constructed 5 primitive productions,
no manual witness provided. At 300k ordered case 20 uses 1,554,380
primitive-row evals vs obligation 1,311,811, but projection buys fewer
full evaluations at greater paid cost. Case 20 still unresolved at the
primary cap. Global wall cap on 10 means not a complete 300k comparison
for that cell. V178 historical failed diagnostics unchanged.

## Reproduce and next question

From v179_development (restore complete archive to a separate directory
before reruns): sha256sum -c engine_frozen.sha256 and inputs_frozen.sha256;
PYTHONPATH=. python -m unittest discover -s tests -p 'test_*.py'.
Frozen audit/run.py expects fresh results directories; run without args
then with diagnostics, then audit/replay.py. See references.json and
make_references.py (references produced after inputs frozen, not present
in children). Complete raw archive includes abort, all runs, audits, logs,
cases and code. Full legacy 80-formal-case regression and whole-repository
tools/verify.py not rerun; no merge or default promotion.

V180 recommendation: retain ordered root probing as a promising control;
don't promote the paid projection strategy. Investigate necessary-information
certificates for proposed cut interfaces and demand propagation through
multiple levels. For finite cut A or B => C, B subset C is necessary;
if an A-row and a not-C-row have the same candidate interface value,
no predicate on that interface can satisfy both implications. Show such
an exclusion and automatically refine the interface, then compare
construction cost vs exhaustive synthesis; distinguish expressibility
from a bounded search failure. Seek decision-relevant cheaper projection,
adaptively purchasing support only where its estimated savings justify cost.
Keep supplied strategy vs discovered construction explicit.

## NOT IMPLEMENTED
- Full generic recursive goal-directed or bidirectional symbolic synthesis;
  root probes only, with supplied scheduling.
- Automatic partition/interface discovery and cross-representation transport;
  cut interfaces remain supplied, as V178.
- Universal proofs for finite expression contracts, proof refinement on new
  grids, unrestricted reasoning, loops, recursion or variable-length programs.
- Learning operation activation, search strategy, information acquisition,
  cost model, or the scheduler itself. All policy caps supplied.
- Integration of catalogue with all legacy routes, natural-language coverage
  or complete one-core solver; older proof path is separate.
- Independently implemented symbolic proof checker, independent external
  test cohort, G2 weak-reasoner amplification, strong specialist baselines,
  broad complexity or mathematical novelty proof.
- Full inherited historical archive verification and legacy 80-case
  re-evaluation, default promotion or merge.
