# V158 · Checked local and hierarchical optimization bounds

15 December 2026. Opt-in bound composition and existing-search adapter.
Prior status V157_STATUS.md. Every inherited psolve source is byte
identical; only psolve/bound_composition.py is added. No new T opcode,
agenda operation, task kind, cap-set-specific rule, or branch-choice
heuristic. New finite proof-producing bound checks are explicit Python
adapters and ordinary T coverage/sum queries, not learned proof rules.

## Why the old dimension-5 route cannot start

Existing P.MAX_GROUND=128, P.MAX_ASSIGNMENTS=2000000 and experiment
assignment cap 600000, unchanged. Cap-set d=5 ground = 243, ordered
triple assignment space = 14348907; old context fails ground size cap
before a literal table, transport or optimizer is opened. Raising
trials cannot change admission. Even a raised ground cap alone would
leave the assignment budget. V158 does not alter either limit.

## Checked local-bound mechanism

For an avoiding-conflict cardinal maximum, restrict ground to block B.
If its induced conflicts have maximum at most u_B, every original
feasible subset S satisfies |S intersect B| <= u_B. For integral
positive weights w_B and denominator D, verify every original element
has total block weight >= D. Summing inequalities yields
|S| <= floor(sum_B w_B*u_B / D). This also holds on each residual
search mask by using its local restriction.

- The bounded candidate grammar groups tuple-valued vertices by fixed
  coordinate values (all free-axis combinations up to width 8, ranked
  by block sizes), plus seeded index chunk partitions. The optional
  generic conflict-block overlapping cover uses degree coverage and
  singleton slack. No geometry, field arithmetic or expected optimum
  supplied. These are explicit candidate strategies, not a learned
  arbitrary decomposition grammar.
- Exact local tables for <=12 vertices (4096 masks) are generated using
  the existing branch law: if a conflict occurs, every valid subset
  excludes some member of that conflict. The independent verifier
  instead enumerates every feasible local mask and performs a
  max-over-subsets transform. A named local pattern hashes size and
  normalized positional conflict masks. Identical patterns reuse one
  exact table, no assumed semantic isomorphism. Verify the actual
  induced conflict relation on each block; reject weaker or otherwise
  foreign local pattern evidence. Verify coverage with literal counts
  and an ordinary T forall/total query. Root inequality uses ordinary
  integer T total and floordiv.
- At most 24 covers / 512 blocks per cover / 262144 local-table entries,
  positive integer denominator and weights <=512. Empty or unsupported
  grounds abstain on this path. Unchecked or foreign serialized
  certificates, bad local tables, incorrect induced conflicts or
  missing coverage never authorize a bound in the verified adapters.
  In-memory objects remain within the trusted runtime, not a hostile
  Python execution sandbox.
- CoveredMaximumSession keeps the prior greedy initialization, branch
  selection, frontier, seen set and node budget. Only its offer upper
  bound changes to min(previous packing bound, all checked covers).
  Per-block mask-to-bound lookups are compiled after verification.
  No proof of optimum while frontier upper > feasible incumbent.
- The new named exact-search proof is a bounded subproblem optimization
  result (<=32 vertices, <=100000 expanded nodes) and verified local
  covers. Replay the same deterministic exact search independently
  before accepting the name. Each larger block must match the full
  normalized conflict pattern, including its positional labels.
  Root bound is inherited by every residual subset, capped by residual
  cardinality. No giant 2^27 table. Combine with the small-mask tables
  by taking the minimum of their valid upper bounds.
- Actual existing V157 optimizer task adapter registers bound evidence
  against one positive checked singleton transport ID. It rejects
  foreign proof dependencies and source/parameter bindings. Ordinary
  T term tasks independently verify coverage and root arithmetic;
  the original VerifiedMaximumSession checks the original witness,
  and its unopened greedy seed/frontier is reused (one greedy call).
  Pending state resumes within the admitted node cap.

## Primary frozen measurements

Exact V156 projection certificates for d=3 and d=4 replay; their full
support families compare with independent pair oracle only after
projection, never used for bound construction. Prior V156/V157 theory
and certificates retained. Initial engineering pilots chose candidate
caps before freezing the reported protocol; measurements are not
blind heldouts. Separate unrelated weighted-cycle control and
random finite-hypergraph regressions check generality.

| cap-set d3 nodes | Unchanged optimizer | Checked local bounds |
|---:|---|---|
| 3000 | [9,13] | [9,12] |
| 12000 | [9,12] | [9,11] |
| 48000 | [9,11] | [9,10] |
| 100000 ceiling | [9,10] unresolved | [9,9] exact at 75847 |

d3: 8 covers, 7 local patterns, 16912 local table entries; root upper
12. Replay the named 27-point exact search proof (9) from the actual
completed frontier. Previous baseline used its full 100000 nodes,
whereas new search exhausted after 75847. Actual wall diagnostic:
baseline about 1.99s, enhanced about 2.46s plus .05s setup; fewer
expanded nodes and stronger proof, not a measured runtime speedup.

| cap-set d4 nodes | Unchanged | Small local tables | Local tables + named d3 search proof |
|---:|---|---|---|
| 3000 | [18,49] | [18,36] | [18,27] |
| 12000 | [18,48] | [18,35] | [18,27] |

d4: 12 small covers / 12 named table patterns; root upper 36.
Four larger covers use the one proved 27-point pattern; root upper
27. At equal 12000 nodes, upper 48 -> 35 -> 27; feasible 18 unchanged.
No proof of d4 optimum. Replay of the larger subproblem proof is paid
in setup (about 2.38s), not hidden in construction cost. Runtime
diagnostics at 12000 nodes about 8.71s baseline, 9.62s local, 8.90s
hierarchical excluding setup. No statistical performance claim.

## Dimension 5: genuine progress without global admission

Separate opt-in bounded finite-ground preflight cap 256. No increase
to the historical 128 ground limit or assignment cap. For unrestricted
cardinality maximum with admitted universal selected-subset chain,
replace only the subset's ground with an exact block restriction.
Each small original-source projection reuses P.projection and its
existing checker, with complete traversal. The global feasible set
restricts to a feasible block solution because the universal relation
is unchanged. Each block must be within the original finite ground,
and coverage is checked. Crucially no complete 243-point projection
or original full maximum task is claimed.

- Two small covers, 54 blocks of 9 elements; one named local pattern
  repeated; each local projection visits 729 ordered assignments,
  upper 108.
- One larger cover, 9 blocks of 27 elements; every block exactly
  matches the named proved d3 conflict pattern after restriction.
  Each local projection has 19683 ordered assignments; prove 9 in
  each by replaying the shared proof once, sum to upper 81.
- Separate local assignment allowances 4096/32768, bounded to small
  restrictions, and limited numbers of covers/blocks. The 63 block
  restrictions total 216513 ordered assignment visits per generation
  pass, repeated to check, not 14348907 global ordered assignments.
  Small tables plus search replay cost are reported separately.
- Four generic greedy passes with 972 vertex offers using incremental
  universal assignment checks. Every resulting incumbent is checked
  in the original literal predicate; best cardinality 37.
  Final certified interval [37,81]. No known exact answer, and no
  branch-and-bound global optimization at dimension 5.
  Root-bound construction/replay wall ~.49s small covers, ~3.33s
  larger cover; greedy ~.88s (diagnostic single run).
- The new local cap 256 is explicit. Dimension 6 has 729 points and
  is outside this path; no unbounded scale claim. No arbitrary
  quantifier/objective support is claimed for large source restriction.

## Other tests and actual task graph

Unrelated odd cycle on 15 integer vertices: all 15 edge blocks weight
1, each point covered twice. Coverage inequality floor(15/2)=7
establishes the optimum with zero expanded nodes; previous optimizer
root bound 8 and one expanded node. Independent bitmask enumeration
agrees. This is a small sanity control, not evidence of a large speedup.

Actual task control: fresh V157 runtime replays previous checked cap
representation, registers validated bound certificate, performs
8 ordinary T coverage and sum pairs, optimizer pending at 1024
expanded nodes and done at 3000 [9,12], exactly matches direct
enhanced search; retains same session with one greedy call.
Three dim5 coverage and sum pairs also actually discharged as term
tasks. The original dimension5 optimize handler remains unsupported.
Foreign same-name source binding rejects. Random small hypergraphs
validate admissible residual bounds against independent exhaustive
subset enumeration. Tests reject forged pattern tables, deficient
coverage, unrelated local conflicts and tampered exact search result.

## Remaining limitations / next gate

Pattern equality is exact positional induced-conflict matching, not
discovered equivalence under arbitrary bijections; block candidate
generation is supplied. Larger named search proofs are exact replay,
which costs resources and is not yet a small proof DAG. The optimizer
still uses historical greedy/branch policy; no general strong-bound
discovery beyond explicit block/coverage strategies. The new task
adapter registers checked bounds before dispatch; it does not
autonomously schedule all bound discovery, candidate evaluation and
proof acquisition on every residual state. Source restriction bypass
is an opt-in bounded route, not a general solution to admission.

Recommended V159: turn candidate subproblem selection and bound
acquisition into an adaptive task workflow, reuse exact named
subproblem results behind checked matching, and measure whether the
engine chooses more useful covers under proof/search cost budgets
on unrelated held-out problems. Investigate general overlapping/
composed restrictions and proof-size economics rather than inventing
cap-set-specific operations or merely raising resource limits.

Run records, certificate names, exact commands and validation:
runs/v158_development.
