# A cost theorem in the engine's description language (V111; Strand A, first instance)

**The setting.**
- A *description* of a small-case sequence a(n) is a verb relation: sum_i c_i · B_i(a)(n) = 0, with exact rational
  coefficients.
- Its pieces B_i are shifts a(n − s) for s ≤ S, times powers n^j for j ≤ J, together with the powers n^j themselves.
- A description with p pieces is accepted only if:
  - its coefficient null space is one-dimensional on the visible terms;
  - there are at least p equations (one more than the p − 1 that the null space needs);
  - it predicts h held-out terms.

**The witness.** A certificate: every relation with at most p pieces fails on the visible terms. Either no non-zero
null vector exists, or the held-out terms are mispredicted.

**Proposition.** Given that certificate, any accepted description needs at least p + 1 pieces. With the largest shift
s ≥ 1 that such a relation uses, accepting it requires at least (p + 1) + s + h terms of the sequence. So the cost of
the next step up is at least

    C_next ≥ sum over the sizes n_1, ..., n_k of c(n),   with k = (p + 1) + s + h − (terms already held),

where c(n) is the cost of one small case of size n.

**Proof.**
1. *Pieces.* A relation with p + 1 pieces has p + 1 unknown coefficients and one scaling freedom, so a unique
   description needs p independent equations. Acceptance needs at least p + 1 equations.
2. *Equations.* Each equation is the relation at one n, and it uses a(n − s), so the first s terms give no equation.
   p + 1 equations therefore need p + 1 + s visible terms.
3. *Held-out terms.* h more terms must lie beyond the visible ones.
4. *Cost.* Every term is one small case, and the small cases are disjoint evaluations. Their costs add.

**Use in V111.**
- **Where it is used:** the small-case task sets its target number of terms with `terms_needed` after each failed
  description. The scheduler predicts c(n) by a geometric fit to the measured times (a timeout counts as a lower
  bound).
- **What it yields:** the predicted C_next is the threshold in the task's gain table. If C_next is more than the time
  left, the task is predicted unable to pay, and the time goes elsewhere.
- **Status:** the inequality is proved. The fitted c(n) is an estimate, so decisions based on it are labelled as
  estimated.

**Limits.**
- **Model-bound:** it holds only for this description language.
- **Not a general theorem:** the Strand A question (a witness bounding the cost of the next step in general) stays
  open.

### V142: construction vs execution vs acquisition
For a surface expression with named calls, count unique surface action
nodes separately from unique primitive action nodes of its expansion.
A named fragment may lower the former while leaving the latter and
ordinary certificate work unchanged. Neither construction metric alone
bounds actual compute or search size: the action alphabet also affects
the branching and observational quotient. In experiments, compare
first attainment of a common fully expanded quality score, and record
the entire cost/trial/wall/queue-bounded continuation separately.
Acquisition (previous discovery, mining, verification), search,
execution, proof verification and repeated solving must not be silently
combined or omitted. Exact local certificate reuse avoids repeated
proof preparation after the first paid miss only; unrelated contexts
still pay verification. The 3-to-1 verification count is a finite
mechanical result for three equal-key requests, not a general wall-time
theorem. No global completeness or optimal name-selection theorem.

### V143: control costs
Separate cost to acquire and replay the prior pilot traces,
symbolic policy selection, per-lane literal acquisition, search,
verification, and downstream optimization. Allocated trial count
sums across all independent lanes; sharing definitions does not
make their search prefixes free. A paused run is not comparable to
a fully budgeted control as a pure test of scheduling: compare with
matched pause controls, quality and first attainment on held-out
instances. The finite allocation minimum certifies a selected
ranking and its witness, not future resource optimality.

### V144: acquisition and irreducibility boundaries
Separate the accumulated discovery cost, reused historical prefix
work, 33,680 new successful measured pilot trials plus 6,144
discarded pilot trials, model-selection cost, per-task purchase
decision, table acquisition, all allocated lane trials, proof and
solve cost. Ordinal quality rank and heuristic activation fee
define a decision objective, not a universal computation-cost
identity. Less setup versus round-robin does not establish savings
versus a primitive-only lane, nor amortized acquisition benefit.
Support family irreducibility does not imply irreducibility of
ordinary symbolic formulae. Generic node-bound search may
continue to improve without any representation change.

## V145 measured work identity

If fresh searches at increasing ceilings expand n_1,...,n_k nodes,
the deterministic in-memory retained search expands n_k nodes in
total across the same checkpoints, provided the conflict family,
initialization and branch order are identical. Repeated expansions
avoided = sum(n_i) - n_k; not a CPU/wall-time identity. Stale heap
pops, setup, proof verification, memory and original witness checks
are separate costs. Both retained and fresh results recheck witness.
Gate decision pays independent proof replay/frontier computation;
table acquisition and allocated trials are tracked, but 398 fewer
trials and 960 fewer setup entries than the delayed control still
cost more CPU in this cohort. No equivalence between typed
construction trials of different lanes, or guarantee of CPU benefit.

## V146 heterogeneous tasks

Exact duplicate descriptor admission reuses the existing record
within one runtime, not a repeated proof or search (30 duplicate
submissions across ten external runs). This is structural identity
including bindings/options/dependencies/claims/depth, not a proof
of semantic equivalence; host adapter configuration fixed. Work
ledger counts construction trials, optimisation expanded nodes,
proof calls and term calls separately. A global transition ceiling
is not equivalent to CPU or elementary evaluation cost. Meta
allocation itself consumes representation/proof/solve resources,
and the actual-order greedy baseline matched all four optimum
batches without that overhead. A mathematically checked allocation
does not establish computational benefit. Reified task population
and explicit symbolic generation enable future work/benefit
accounting, not automatic optimal scheduling.

## V147 explicit proof task work and fusion

Count complete lane transitions, actual construction trials, context
certificate attempts, term calls and CPU separately. Fresh/forced
legacy parity means reification by itself does not reduce search
or proof work. 87 unique proof task IDs and 755 repeated exact
requests across twelve independent runs; legacy already caches
same identities. Distinct allowed names can reduce search latency
and expand to an existing proof task. Rejected-prefix grouping
reduces administrative transitions not unique proof calls or
construction trials. On exclusion, 758 -> 198 transition count
and descriptive 17.135 -> 12.031 graph CPU s, still above legacy
9.434s. No benefit in three other cohorts; conditional composition
not a universal CPU identity. Scope interleaving comparison matches
per-scope traces, not a measured multi-task throughput improvement.

## V148
Acquisition: 1,285 evaluations of candidate expressions (123,072
sample operation evaluations), 194,505 offered expression nodes,
cost 3; 2.352 CPU s extraction and 1.817 CPU s search. These are
additional one-time costs, separate from runtime query/graph CPU.
Named query and manual query may cause identical dispatch traces
without equal query evaluation cost. No improvement in unique proof
calls or math search trials follows from caching; graph count and
time gains conditional on useful repeated cached negative requests.
Four new problem families supply zero such fusion opportunities at
the fixed budget. Matched trials are not necessarily matched CPU.
On new sizes (same exclusion family), 758 -> 198 graph transitions
and 21.463 -> 15.510 CPU s (manual 16.192, legacy 14.140), with
identical 25 unique proofs and 4097 construction trials; no guard
failure. Old-size wrong-proposal ablation has 307 guard rejections,
no fused groups, 842 transitions and exact atomic mathematical trace.
Selection overhead can worsen cost even when correctness holds.

## V149
The event-count lower bound for a verified leading negative run of
length n>=3 is n atomic lane integration transitions and at most
two fused transitions (query and integration), independent of
whether identical emitter/query descriptors are reused. It ignores
lookahead and ordinary T evaluation CPU. Count disjoint trace
intervals rather than overlapping windows. Historical 1258 estimated
saved events over 16 exposures, 8.828 ms/event calibration from
single old-domain paired graph CPU. 5.571 s one-time total acquisition;
forecast average 0.694 s/exposure, break-even 9 hypothetical exposures.
Different workloads or timing can reverse admission. Same trial
budgets, unique proof checks, and certificates are the invariants,
not equal total CPU. Descriptive fresh evaluation includes acquisition
separately from graph CPU and compares legacy and always-fuse.
Primary totals: 1747 atomic vs 627 always-fuse vs 653 economic
transitions, graph CPU 90.500 / 73.843 / 76.429 s, legacy 70.728 s.
V149 plus acquisition 82.000 s. On both useful exclusion-like
cohorts the local floor declined 16 requests, reduced fusion groups
37->27 but increased transitions 198->211. Neither CPU nor event
count improved versus warm V148. Cold gate declines all 307 exact
negative opportunities and preserves 758 atomic transitions, but
still incurs a host probe and offline acquisition already paid.

## V150
Evidence reuse avoids pure operation calls, not the cost of a cache
lookup, portable typed key encoding or live guard. On old positive
3,909 pure-work requests (1,265 primitive, 1,379 descriptor and
1,265 typed surface) become 102 computations plus 3,807 hits.
On fresh exclusion-nested 4,653 become 102 computations, 4,551 hits.
Same population transitions and proof work as V149. Bounded cache:
if full, compute without retention; exact semantics unchanged.
Evidence purity/identity narrow structural condition, no theorem of
end-to-end CPU reduction. Cold screen itself incurs real cost and
only forecasts acquisition payoff based on prior measured history
and observed disjoint administrative events. Continue on retained
frontier; charge actual synthesis if admitted, zero trials if not.
Across five primary workloads 1949 atomic, 711 V148, 737 V149 and
737 V150 events; graph CPU 127.460 / 116.004 / 114.420 / 117.519 s.
Isolated pure-work comparison on two useful workloads 2.671->0.392 s
and 4.620->0.746 s, but corrected overall aggregate V150 slower than
V149. Predicate/descriptor keys still encoded on each lookup; work
ledger is not free. Scope-bound structural interning is next,
not extra specialised proof or policy operation.

## V151
A local structural node key is type plus exact atom or immediate child
slot sequence/set; successful carried reference lookup does not
recursively regenerate the typed wire. On old_positive reintern
325886 visits, carried 7462 (same 183 nodes), same 102 computations /
3807 hits / 211 events. Fresh matched V150 wire vs V151 evidence-path
CPU .375->.067 s; nested .573->.077 s; new scaled nested .661->.087 s.
The V151 subtotal includes candidate reference checks and their arena
interning, without double-counting nested arena timing. Full graph
11.922->11.702, 14.779->14.443, 35.033->33.522 s, respectively;
one run each and replay variation. Null/other families show negligible
local gain, nonaffine fresh slightly slower (22.402->22.734), quad
historical 46.215->48.665. No general speedup theorem. Cost of immutable
local structures and retained candidate snapshots is bounded in node/
record counts, not a byte bound. When full, exact typed-wire computation
is retained as fallback. All portable outputs and actual task checks
preserved; no claim of resource optimality.

## V152
Local reference composition avoids recursive structural descent through
already held operands; wire caching can avoid serializing identical
substructures. The original portable digest still hashes all bytes;
cryptographic output and event/result identity unchanged. On the old
positive lane 112 static validations, 36 hits, 13315 unchanged row hits
and 77 composed projections. With wire cache 9667 subtree wire visits,
without cache 249939 (same 112 digests, events, and proof work). Optional
descriptor template mode: 3 fixed templates and 76 bindings; structural
visits 104860 -> 27489. Same 211 events. Actual generic 48-source workflow:
57 unique tasks and 312 duplicate admissions; 57 static validations and
312 static-validation hits, 57 portable digest builds. No proof claim
or task transition skipped. Generic runtime .158 -> .131 s; one pair,
not a statistically robust global improvement. In original lane
11.564 s V151 current wire vs 12.143 s reference replay (11.511 s repeat)
and 11.638 s template mode. Whole CPU not guaranteed to improve; nested
timing counters overlap and must not be blindly summed. Cap fallback
can be expensive. Count caps and retained wire-byte cap are explicit;
not a total memory-byte or complexity bound.

## V153
Caching region results avoids executed generated subcomputations, not
every elementary instruction. A hit at a parent also avoids calls to
child regions; region request counts depend on selected boundaries and
short-circuit, hence not a common instruction unit. In the initial
positive lane 179/295 compiled-plan hits, 6636 cross-region hits,
same 211 events. Fine shared vs plan-only computations 15540 vs 19075,
but evaluator CPU .474 vs .357 s (before raw preparation timing fix).
Fresh held-out 54-task workflow: corrected seeded fine 32349 computations
/ 31096 cross hits, coarse 1206 / 1332, coarse-plan 2664, same events
and outputs; 72 raw scope-query fallbacks for order safety. Whole CPU
.206 wire / .530 fine / .326 coarse / .303 coarse-plan.
No blanket evaluation acceleration.

Fixed exposure sweep over 10 snapshots (identical values in all modes):
bound 64: wire .0084 s, coarse .0137 s; 512: .0360/.0168;
4096: .2384/.0451; 16384: 1.0039/.1414. 728 coarse-plan computations
vs 114 coarse at all four exposures; 307 cross hits, parent hits avoid
additional child calls. This isolates amortization of more expensive
repeated work under the same reuse policy (up to about 7x in this
controlled diagnostic), not reliable performance on arbitrary tasks.
Cheap or changing work can reverse gains: small generic and mathematical
examples generally slower than fresh T.fast. Entire graph CPU often
similar/slower; no more solved problems at equal trials. All timing
descriptive, individual CPU readings; counters across distinct hash
seeds may vary with legal enumeration/short-circuit order. Replayed
exact seeded traces verify no state/semantic difference.

## V154: observed region economics (not a runtime theorem)

For region r, observed recurring-key recomputation effort B_r and
key/admission overhead H_r give empirical score B_r-H_r. Repetition is
based on exact typed input keys across actual invocation boundaries,
not output equality. Positive score and two or more invocation supports
are eligibility; ordinary T ranking and syntactic containment dominance
choose a bounded portfolio. Inclusive CPU at nested regions is not
additive. Measured H omits whole-plan/dispatch/name matching, evidence
and selection costs; actual repeated-work horizon can change. The
experimental total includes discovery and deployment; all accuracy
checks are independent. No universal speed guarantee, no claim that
positive score implies positive end-to-end saving. See V154 STATUS.

## V155

Profile the checked projected key, not equality of outputs. Factoring
can turn large changing rows into recurrent exact input values. The
additional cover discovery, certificate checks, projection guards,
key and plan overheads are real costs, included in elapsed process-CPU
experiment totals. Same named syntax plus projected access values
does not imply a positive economic outcome; invalid paths, expensive
learning, unchanged whole inputs and dependency drift can erase it.
Use separate full/projected tags; no projected result is admitted
after a failed speculative read. Evidence about cost is not a proof
of invariance, and a structural expansion certificate implies no
general efficiency bound.
