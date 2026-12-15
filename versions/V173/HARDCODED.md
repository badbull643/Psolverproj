# V105 · everything built in by hand (charter §2c); V106 additions at the end

Written by Claude. This lists every item that Claude chose and the engine did not construct. Each entry is marked
against the V104 list (`versions/V104/HARDCODED.md`):

- **removed** means the item is gone, or the engine now derives it.
- **kept** means it is unchanged.
- **new** means V105 added it.

The charter asks for the list to shrink. The honest count is below: V105 removes or demotes several V104 items, and
it adds new ones, mostly the search limits of the new mechanisms.

## Core (arguably necessary)
- **The problem format.** Changed: it is now one closed term in a small typed language, made of domains, binders,
  arithmetic, comparison and logic (see `FORMAT_GUIDE_T.md`). The old `KIND` / `ok` / `score` fields are read off the
  term and are no longer separate choices. The `opaque` escape hatch stays for steps the language cannot express.
- **Typed domains.** Kept: integers, cells/points, subsets, sequences, tuples, permutations, functions, colourings.
- **Evaluation.** Kept: it runs in time-capped worker processes. Terms are compiled to Python with memoised invariant sets.
- **Exact rational arithmetic, null spaces, CP-SAT.** Kept.
- **Constancy.** New, and the only built-in relation: a description is "this verb-built quantity is constant".

## V104 items removed or demoted
- **The four numeric description families.** Demoted: they are now a fallback that runs only after the verb
  relations. `PSOLVE_FAMILIES=0` switches them off for ablation, and with them off the verbs alone rebuild O01, O04, O10,
  O13 and O17. The families have not been deleted, because deleting them still costs answers on O05 and O10 at 60 s.
- **The stage order and time shares.** Removed as fixed settings. The engine now decides them from its own record of
  which stage produced the answers it kept (§ self-application in `DESIGN.md`). The V104 values survive only as the
  prior for a key with no record.
- **The fixed constraint vocabulary of the learning loop.** Partly removed: named families (requirement and forbidden)
  are constructed from the problem's own condition term, not chosen from a list.

## New built-in items
**Verbs** (`verbs.py`, `termverbs.py`):
- On sequences: shift, difference, ratio, plus, times, partial sum, partial product.
- On terms: restrict, transform, collect, lift, combine, name, compare (anti-unification), and simplify (three
  one-point rules: `member(x,{e})` becomes `x = e`, and `exists`/`forall` over a singleton substitute the element).
- Limits on relation search: shifts up to 4, powers of n up to 2, relation size up to 7, and 2 held-out terms plus a
  margin of 2 equations.

**Naming** (`naming.py`):
- Two anchor shapes in a condition term: a `forall` over the ground set (requirement family) and a negated pattern
  over chosen elements (forbidden family).
- Naming is tried after 6 learned facts.
- Prediction is certified on every predicted instance.

**Library and abstraction** (`run.py`):
- Procedures are stored with origin, payoff, uses and misfits, and tried in the order 2·payoff + uses − misfits.
- Level 2 compares only requirement families, and only across different problems.
- A shared template whose top is a hole is not named.

**Schedule prior:** full-size stage first with a 3 : 1 weight for optimisation over subsets, otherwise small cases
first with a 1.5 : 1 weight. Shares are clamped to 50–80 %.

**Audit fixes** (V104 audit):
- Several hypergeometric fits are no longer read as a certificate of no fit.
- A singular recurrence system is no longer a certificate.
- Sequences with fewer than 4 non-zero terms are not extrapolated.
- A description needs at least 3 held-out checks (V104 needed 2).

## Kept from V104 unchanged
Everything else in the V104 list:
- the yes/no predicates and features;
- the build transforms and their priorities;
- the local-search moves and counts;
- the probing limit of 4;
- the 60-sample monotonicity test;
- the explanation check sizes;
- the learning-loop limits;
- the small-case limits;
- the evidence ranking;
- the Qwen harness settings.

## Count
- V104 list: about 25 distinct choices.
- V105: 3 removed (stage order, time shares, fixed constraint vocabulary), 1 demoted to fallback (the four families),
  and about 9 new (the verb sets, the relation limits, the anchor shapes, the naming threshold, the library ordering,
  the level-2 rules, the schedule prior and clamp, the simplify rules, the stricter held-out rule).

The list did not shrink in V105. The new items are smaller and more general than the ones they replace or demote,
but they are still choices. The next targets are these:
- delete the four families outright, once the verbs cover O05 and O10;
- derive the anchor shapes from compare, by anti-unifying conditions;
- let the schedule record set the clamp too.
# V106 · built-in additions (declared, charter §2c as clarified by Daniel: allowed where a problem needs them)

| Item | Why it is needed | Notes |
|---|---|---|
| Interval rules for + − × (by constants), and for `=`, `<=`, `<` | O06, O18: unbounded searches with bounded solutions | exact |
| Ordering by score for inner max/min over fixed domains | O02 small cases | exact; changes speed only |
| Translation invariance test (150 samples) | C02 | sample-checked; labelled in the evidence |
| Closure under subsets test (300 samples) and level ordering | C02 | sample-checked; labelled |
| Domains `reals(lo, hi)` and finite sets of unbounded integers | C02, O14 | core extension |
| Rational grids with mesh 1/d, d in {1, 2, 3, 4, 6, 8} | O14 | settings |
| Polynomial arithmetic, elimination of linear equalities, exact PSD test for quadratics | O14 proof | proves only gaps of degree ≤ 2 |

# V107 · built-in additions (declared)

| Item | Why it is needed | Notes |
|---|---|---|
| Witness representation: the cells off the most common value, or a set's elements; coordinates affine in the size | O02 | the shape of a template |
| Witness search limits: up to 200,000 objects per size, 6 witnesses per size, 4,000 combinations, 14 template sizes | O02 | settings |
| The ratio-growth test that orders relation pieces | witness-directed composition | a setting |
| The promotion inequality (generating time < learning time per fact × instances) | promotion rule | a setting |
| Demotion after 6 attempts with no payoff (half time) | self-application | a setting |
| The trace pattern rule (longest common subsequence up to the step that paid) | procedure naming | a setting |

# V108 · built-in additions (declared)

| Item | Why it is needed | Notes |
|---|---|---|
| Dovetailing: an initial budget of 64 steps, doubling each round; 64 more outer cases per round (unbounded outer) | nested unbounded searches (held-out S1) | evaluation order only |
| The divisibility bound (X = 0 or M² ≤ X²) and the Fujiwara root bound | H2 | exact |
| The stop rule for terms that do not decrease (64 observations) | H1 | sample-checked; labelled |

# V109 · built-in additions (declared)

| Item | Why it is needed | Notes |
|---|---|---|
| Named processes per object type (swap, rotate, change one entry, recolour, add/remove/exchange) | naming processes; invariants | read off the type |
| The quantity grammar: parts, filters (coordinate residues mod 2 or 3), aggregates (count, coordinate sum), reductions (mod 2, mod 3) | sufficient summaries; invariants | the main new built-in |
| Sufficiency thresholds: up to 20,000 objects per size, 3 sizes, fibres ≤ objects/4, pairs from the 12 best singles | necessary information | settings |
| The concept stage's time: 6% of the budget, at most 20 s | | setting |

# V110 · changes to the built-in list

- **Removed (now derived or off by default):**
  - the four numeric families (verb relations cover them);
  - the fixed quantity grammar (replaced by random composition from the problem's constants);
  - the fixed direct-evaluation share;
  - literal-only matching of anchor shapes (now up to negation).
- **Added (declared):**

| Item | Why it is needed | Notes |
|---|---|---|
| Parts of objects per type (what an object is made of) | quantities | core |
| Random atoms: residues, equalities, comparisons of coordinates; aggregates count, sum, max, min | generated quantities | the shapes are built in; the moduli come from the problem |
| Predicate-template atoms, including "a coordinate in {n/2, n/2+1}" | witness templates | **written with O02 in view**: a disclosed risk of overfitting |
| Normal-form rules (commutativity, flips, double negation, constant folding) | compare up to equivalence | |
| Conjecture limits: up to 3 named sequences, plus 1 and n, 2 held-out terms | conjectures | settings |
| Curriculum: 3 drop-one-condition variants | curriculum | setting |

# V111 · changes to the built-in list

- **Removed:**
  - the fixed stage order and shares;
  - the fixed 3 s cap per small case;
  - the fixed direct share;
  - the fixed discovery time.
- **Added (declared):**

| Item | Notes |
|---|---|
| The evidence scale 0–5, and the progress signals (0.1 for a new small case, 0.05 for a new partial answer) | the scale of value |
| Slices of remaining/20 (at least 2 s), at most 12 per plan | setting |
| The V94 constants (0.15 bonus, 3% chance, 3 tries) | from V94 |
| Escalation down-weighting of 0.3 under the V20 estimate | setting |
| Discovery share from 3 to 12 % | setting |
| The monotonicity check on 300 samples for ordering by score | labelled in the evidence |

# V112 · built-in additions (declared)

| Item | Why it is needed | Notes |
|---|---|---|
| The information-level test (all bijections; 60 sampled functions; 30 order-preserving injections) | information levels | measurement |
| Reading interaction from binders over the set (count, exists, forall, member, card) | counting by parts | which term forms are read |
| Three-valued evaluation rules (intervals for counts; Kleene connectives) | counting by parts | standard |
| Local type = the 3×3 neighbourhood pattern of a grid position | multiplicative conjecture | **added after K1's answer was known: a disclosed overfitting risk** |
| Evidence standard: unique fit, informative sizes ≥ unknowns + 2, at most 4 types per prime | multiplicative conjecture | tightened twice after a false fit |
| Plan horizon: 12 slices covering all the time left | scheduler | setting |

# V113 · built-in additions (declared)

| Item | Notes |
|---|---|
| Witness rules (`general.RULES`): seven report patterns with boost, escalate and eliminate factors | the patterns are written by hand; eliminations require a certificate |
| Candidate maps of the ground set: the 8 board symmetries and the reflection of an integer range | read off the type |
| Window sizes 2–4; exact small optima only up to 70,000 objects; heredity from 30 valid samples | settings |
| Rival relations: shifts 1–4 and powers 0–2; up to 4 rivals and 4 resolving cases | settings |
| Continuous optimisation: SLSQP, 12 starts, feasibility tolerance 1e-4, curvature step 1e-4 | the adapter |
| Law adapter: exponents limited to denominator 6; candidate powers {1, 1/2, 2, −1, −2, 1/3} | the adapter |
| Periods up to 2,000 for the quotient move (60 samples) | setting |
| Residual-class cap of 2,000,000 | the certificate threshold |

# V114 · built-in additions (declared)

| Item | Notes |
|---|---|
| The obligation table (`witnesses.OBLIGATIONS`): 7 obligations, their required witness kinds and their constructions | declared core; the links between them are learned |
| Witness emission points and thresholds (smooth counts: primes below 1000; near split: spectral gap below 0.05 or several components) | settings |
| Keys for grouping positions: local type, parities with border, interaction degree, parities | **"parities with border" was written with K1 in view: a disclosed overfitting risk** |
| Separator candidates: highest degree, top third of degrees, all-odd positions | the last is a parity class |
| Symmetry detection on an instance of size 6 when the stated instance has more than 400 elements | setting |

## V115 additions (operations on the problem's own term, `psolve/termops.py`)

| Item | Notes |
|---|---|
| The reduction's shape: an `exists` over sets drawn from an unbounded integer range, with the body read as known members, universal blocks and residual conditions | declared core; the operations themselves (substitution, setting variables equal) are the term language's own |
| Specialisation symbols: the known members plus at most two fresh elements | setting; three fresh elements is the original condition, which is handled by counterexample cuts |
| Limits come only from the existing Bounder (interval reasoning; the divisibility bound, H2) | nothing new about divisibility, primes or any particular operation |
| 64-bit vectorised filtering is used only when a float pass shows every intermediate value is below 2^52; otherwise values are checked one at a time | exactness guard |
| CP-SAT: 400 rounds of cuts at most, 200 cuts per round | settings |

**Disclosure:** V115 was designed after reading the official solution to M1 (held-out S4), which is now a
development problem. The operations are general: the reduction knows nothing about divisibility. But the choice of
what to build was made with M1 in view.

## V116 additions (declared, development)
- `reasoning.py`: three explicit primitive/derived rule definitions, portable literal fragment and replay rules (substitution, single universal elimination, composed elimination). These are supplied, not learned. An operation sequence is data; its generation is still supplied.
- Exact polynomial reader and rational root-bound algorithm; power cap 64 is an engineering resource guard, and unsupported terms yield no proof. Replaces approximate root computation; no new problem-specific divisor identity. Direct nonzero-constant/linear divisor bound is the generic absolute-value inequality.
- Integer magnitude envelope with 2^62 safety margin and range chunks of 65,536; exact scalar fallback. Small finite enumeration when OR-Tools missing, capped at 100,000 combinations; cap yields unknown, never impossibility.
- Symbolic evidence retained at most 40 distinct selected instantiations per evaluation (reporting cap, not a search elimination). Existing two fresh elements, CP-SAT rounds and cuts remain.
- Unsupported literal or explicitly unbounded nested quantifier inside the set reduction makes it abstain; this is a conservative restriction, not a general semantic type system.
- No new hand-selected feature, winning substitution or problem-specific formula. The M1-shaped tests are exposed development controls, not evidence of autonomous discovery.

## V117 additions (upper-bound obligations, proof-space search, arithmetic witnesses)

- Declared goal form: prove an integer upper bound for all members of an ascending integer subset satisfying its body. The constructor, fresh-member assumption, exact dependency extraction and scope are supplied.
- Declared rule forms: conjunction elimination, display-name elimination and universal elimination with a matching established membership fact. Queue strategy, structural domain matching, structural deduplication, premise indexing and dependency extraction are supplied. Bare substitution is excluded as a truth-preserving rule.
- Arithmetic upper-bound rules and Fujiwara inequalities are supplied, not discovered. Witness verification reconstructs exact coefficients and checks arithmetic independently of the Bounder.limit generator; it shares the existing exact polynomial parser.
- Objective (smallest bound, then fewest steps among generated candidates, then index) is supplied. Its finite minimum uses the ordinary term evaluator. No claim of minimum program size over all proofs or self-generated grammar.
- Resource guards: 512 facts, 4096 attempted steps, 256 nodes per derived statement, optional 0.25s constructor deadline, 128 syntactic polynomial degree, 1,000,000 enumeration range. V116's capped optional filters and fallback, fixed CP-SAT and CEGAR settings, and other inherited heuristic routes remain. No guard gives a negative mathematical result.
- Ablation and countermodel probes are supplied experiment mechanisms. Need for a primitive/derived fact is only relative to the admitted proof grammar and target; finite negative probes are only observations. No automated failure-driven rule invention or promotion yet.
- New controls are authored to test nested conjunctions and membership derived through a universal; no holdout, no hidden answers, no problem-specific names in engine rules. Evaluation timing near the cap is not evidence of general improvement.

## V118 additions (proof-program synthesis)

- The action grammar has three admitted rules. Each operand applicability condition is an ordinary set-of term over fact descriptors (operator tag and exact domain key). The schemas, descriptor extractor, link of schema name to kernel action, and predicate/domain constructors are supplied. Serialized schemas are checked against the declared registry. They are not invented by the program.
- The generic bounded path space, breadth-first agenda, structural fact-set quotient, and omission of repeated facts are supplied. For this grammar fact-set equality preserves legal successors and existential return goals. The query is an ordinary existential term evaluated by the same witness scan as object-level existence. Internal domain and return primitives use Python semantics; no opaque callback in the serialized query, but not a self-hosted kernel.
- Bound and fact goals are declared under V117's upper-bound context. The bound checker and shared term/arithmetic implementation remain trusted. Return checks do not prove full-answer correctness.
- Search resources: max depth 8, 4096 states, 16*4096 transitions, 256 nodes per derived term, .25s per normal synthesis attempt, max 4 novel environments in a procedure session, max 16 retained templates. Resource failure is open. V117 proof-space and V116 limits/filters remain labelled fallbacks. Shortest successful program not necessarily best bound.
- Template reuse, explicit premise-query extraction, and tightening via proposed smaller bounds and finite countermodels are supplied strategies. A tightness certificate is sound only with a verified upper bound and an attaining witness under the identical context/environment. No absent finite witness is a proof. No automatic universal rule invention, cross-problem transfer acceptance, permanent promotion, or cost-trained scheduler yet.
- Development controls deliberately expose nested symbolic conditions, derived membership and a loose/stronger bound. 72 transfers are structural renamings and numeric variations of the same exposed formula; not a holdout. No new benchmark claims.

## V119 additions (learned proof-derived operation schemas)

- Supplied mining strategy: connected dependency slices with one sink, boundary-to-operand abstraction, primitive instruction remapping, deterministic content names, and exact per-occurrence replay. Candidate cap 128 / proof, slice cap 5 steps, representation supports 2..8 and up to four operands. Learned code comes from verified procedures, not a declared composite menu.
- Supplied primitive rule type requirements (conjunction, universal, member, named) and domain matching checks. Static requirements inferred from the learned code's boundary usage; exact residual legality from primitive expansion. Ordinary applicability query is generated; residual predicate is a declared interpreter for that program. Return is last conclusion of verified expansion, not an unconstrained learned theorem.
- Supplied description-cost model k+r vs rk, one occurrence per serialized context, positive unit-call savings and >=2 contexts, ordinary maximum for selection, default four selected candidates. No claim of nonoverlapping aggregate savings or real runtime improvement. Context variants designed for development not independent holdouts.
- Supplied opt-in catalog, portable library, local learning session, grammar integration and labelled fallback. Macro grammar max16, input-product guard 16384; previous path/state/deadline and resource guards. Macro matching may increase cost. Macro code cannot recursively invoke another macro; proof expansion remains old primitives. Default primitive-only operation until catalog configured.
- Supplied generic conditional FactContext under explicit premises. No automatic truth assertion, general theorem-schema anti-unification or discovered arithmetic/induction/rewriting laws. Existing bound certificates and previous heuristic/solver restrictions remain.
- No hidden problem-specific names in the learned rule generator. Training/test controls are deliberately authored and exposed. Compare action depth, checked states, actual timing, and primitive proof length separately.

## V120 additions (learned mathematical lemma schemes)

- Supplied exact ordered-rational-ring fragment and type rules: integers/Fractions, variables, parameters, holes, addition/subtraction/negation/multiplication, <=/<. Explicit numeric sort declarations in generic fact contexts; the fresh member of the integer-subset bound context already has integer type. No other parameters are implicitly rational. Sparse polynomial normalizer, exact identity verification, sign/strictness rule, and arithmetic proof replay are supplied trusted semantics.
- Supplied joint structural anti-unification, pair enumeration, premise permutation alignment, repeated-hole sharing, matching and fragment bounds. Pair cap 128, up to 24 alignments, 4 premises, 8 holes, degree 8, 128 monomials, 256 nodes, 16 active lemmas; 16,384 operand tuple guard. First verified alignment is retained; no completeness or universal cost-optimal selection.
- Supplied discovery algorithms: exact constant cone coefficients via elimination, bounded exact single-divisor polynomial quotient, and shared-factor lift. For one-premise failed schemes infer sign guard from quotient, using ordinary finite countermodel probe (default [-2,2], <=20,000 assignments) and independent exact certificate verification. A failed probe is not proof; missing/wrong-sign guards are not assumed. Necessity audits use exact proof or explicit counterexamples.
- The named statement pattern, repeated holes, sign guard, coefficient values/identities and later combined theorem are computed from observed checked proofs. They are not predeclared transitivity/scaling templates. The inference calculus, anti-unification and applicability search are still hand-written. The trusted arithmetic kernel is enlarged by a new checked rule, not by declaring learned conjectures axioms. Existing exact arithmetic and logical checker remain the final judge of the respective proof objects.
- Catalog activation is explicit; learning from generated proofs is session-local. Existing scheduler, CP-SAT and heuristics outside this fragment are unchanged. Exposed synthetic control families are not evidence of general theorem discovery or benchmark speedup.

## V121 additions (proof-producing equivalent representations)

- Supplied exact rational-polynomial equality ideal certificate, identity/span/one-quotient generator, typed binder-free numeric comparison congruence rule, occurrence-path enumeration and independent replay. Shares the V120 sparse polynomial parser and now the same joint anti-unifier with a supplied typed validator/vocabulary. Explicit equation requests are proof goals, not axioms.
- Supplied integer-domain membership-to-numeric-sort rule with explicit proof links. Integer-domain membership now enforces exact integral int/Fraction values and declared bounds instead of loose Python enumeration equality; no arbitrary object set/real-domain typing. This intentional semantic tightening is tested and regression-checked.
- Supplied node-count cost, uniform-decrease orientation test (nonincreasing hole multiplicities), bounded alternative exploration and ordinary minimum/witness queries over legal proof programs. Cost is not actual runtime or general expression complexity. Exact matching and finite search caps remain; no e-graph/equality saturation yet.
- Learned concrete equation patterns and conditional hypotheses from checked examples, including combined factoring-and-zero rule from optimizer-generated programs. Counterexamples to failed candidates use the ordinary bounded witness evaluator. Certified neutral rules retained for explicit exploration. No unproved equation promoted or hidden global learning.
- Finite limits: 4 equality hypotheses, 8 holes, degree 8, 128 monomials, 256 term nodes, 128 pairs, up to 24 alignments, 16 schemes/equation candidates per grammar, 4096 sites, 16,384 operand tuples, bounded program-state/edge/depth. Prior exact-type and proof obligations remain. No held-out validation or general speed claim.

## V122 additions (proof-carrying equivalence classes)

- Supplied bounded e-graph data representation (union-find, operator/child-class canonical signatures, concrete explanation witnesses, congruence rebuild), class pattern matching and exact premise checking. Learned schemes are V121-style certified equalities. Every merge requires an established equality proof using existing V121 checker; graph snapshot soundness independently replays all links. No new proof axiom or trusted equality saturation rule.
- Supplied Pareto relaxation and costs: syntax-tree node count, multiplication weight 4 vs additive/negation weight 1, subset inclusion of atom-dependency sets. Ordinary graph-form minimum/witness terms operate over recorded rows. Fragment/depth/frontier limits mean no universal minimum or semantic information-necessity claim. Proof construction cost is recorded but not optimized.
- Default graph caps: 6 rounds, 192 concrete nodes, 24,000 class-match invocations, 2,048 proof steps, frontier 24/class, 48 extraction rounds, 20,000 candidate relaxations; smaller graph-action caps explicitly supplied (4/96/8000/1024/12/24/8000). Cyclic classes represented, finite checked term proofs extracted. Existing typed numeric fragment limits still apply. Budget/unsupported syntax may preclude discovery.
- Shared normalization replaces individual rewrite actions only in optional grammar mode. Outer facts still structurally keyed; expanded local graph proofs checked by old proof kernel. Newly learned conditional subtraction and work-alternative rules come from checked observations, not manually registered equations. No benchmark speedup or held-out generalization established.

## V135 additions (paired policy interventions and joint control)

- Supplied finite intervention modes, structural pending-goal ranking
  (shared open meta counts, exact duplicate goals, free-variable overlap),
  task interaction keys, original base-pop schedule and bounded rank caps.
  Shared variables are not certified proof-sharing opportunities.
- Supplied paired outcome order, conservative full-probe charge for
  budget-open results, equal-proof-cost factorial comparison, support
  >=2 distinct winning original contexts, no observed loss and no
  unexpected negative-control proof. Feature keys and reward tables
  remain developer-designed; route modes computed from training runs.
- Supplied synthetic families, partitions and resource limits, finite
  selection candidates. No individual action causal estimator, online
  resumption, statistically calibrated confidence, autonomous curriculum,
  general semantic equivalence, or kernel changes.

## V136 additions (exact-state counterfactual experiments)

- Supplied checkpoint trigger (first distinct pending alternative from
  pop >=2), one structural joint-ranked alternative excluding identical
  resolved terms, snapshot schema and deterministic reconstruction.
  Later thresholds 4/8/16 supplied in supplementary diagnostic only.
- Supplied equal continuation caps, unchanged original envelopes,
  comparator (both checked bundles and equal work/information), probe
  accounting, conditional break-even reuse calculation, feature maps,
  >=2 distinct winning context gate with zero losses or uncertain
  comparisons and zero unexpected negative-control proofs.
- Supplied four finite candidate policies and training/validation tasks.
  No automatic experiment-task generation or calibrated uncertainty.
  Optional live policy changes at most one selection, no online probe
  purchase, no prefix-injection or newly trusted primitive rule.

## V137 additions (paid live forks)

- Supplied trusted frame schema, explicit clone rules, first eligible
  decision, original structural joint-ranked alternative, fixed pilot
  quota and half-remaining-resource allocation, no pilot merge except
  completed independently checked bundle adoption.
- Supplied shared-meta/rigid-mask features, capped bucket keys,
  structural-screen predicate, minimum support 2 training contexts,
  disqualifying observed losses/incomparables/negative proofs, six
  finite acquisition modes and lexicographic validation objective.
  Routes and selected mode derived from observations, not hand-set.
- Supplied exposed synthetic task families, partition names, limits and
  single-trial amendment after engineering smoke but before primary
  measurements. No entropy estimator, learned feature invention,
  dynamic experiment site/sequence, statistically calibrated guarantee,
  total CPU accounting or automatic default profile integration.

## V138 additions (rolling opportunities and reservation)

- Supplied min pop 2, max pop 24, at most six observed sites/two retained
  alternatives/two purchased pilots, fixed pilot caps with half-remaining
  allocation, six-expansion progress window, rigid-support/transmission
  and pending-count/checked-node features, fixed lexicographic scores.
- Supplied strict worst-gain gate, >=2 distinct winning training contexts,
  no nonpositive/incomparable/negative proof, fixed candidate modes,
  synthetic tasks and splits. Routes and policy selection derived from
  checked records and ordinary finite minima, not hardcoded winners.
- Supplied post-primary reservation extension context features and site
  ordinals; all historical training sources in a class must show gain
  at selected ordinal. No future observations available at runtime.
- Supplied explicit engineering partial-reuse route and exploratory
  timing subset (not learned/fit/selection data). No CPU-aware fitted
  acquisition, general entropy measure, kernel change, persistent
  frontier or default profile integration.

## V139 additions
- **New:** manually admitted finite universal subset projection schema,
  scalar/domain/inner-quantifier whitelist, ground/arity/assignment caps.
  Witnessed supports and their inclusion-minimal antichain are derived
  from literal terms, not supplied or cap-set-specific. Ordinary
  projected term is generated; schema selection is still explicit.
- **New:** generic greedy construction (32 restarts seed 0 in fixture),
  conflict-exclusion branching, degree ordering, disjoint packing bound,
  maximum expanded-node and count-enumeration caps. These are manually
  chosen generic mechanisms, not learned. Exact result only with
  verified matching bounds. No CP-SAT dependency added.
- **New:** opt-in four-mode ablation, execution-local LRU capacity 2048,
  exact term and live versioned-index keys, exact certificate text keys,
  read-only bindings and prefix sharing. No memoized proof acceptance
  or result reuse; shared objects internally assumed immutable. Cache
  policy not learned, measured CPU not yet acquisition objective.
- **Fixed:** generic forbidden probe arity completion no longer counts
  a timed-out unfinished arity. No change to original encodings.

## V140 additions
- **New supplied:** bounded Cartesian grammar of 576 relational recipes
  (selection polarity, tuple image, containment filter, two quantifier
  choices, membership polarity and negation). Training, validation and
  transfer fixtures, exact sample screening, row/element/syntax ranking,
  stable tie index, finite assignment/local-pattern caps and static
  membership-dependency admission. The selected composition is derived
  from training truth tables via ordinary minimum/witness; not a
  hand-declared recipe winner. The grammar and stages are still chosen
  by us.
- **New supplied:** generic local-membership pattern construction from
  primitive terms, separate from the learned recipe. Exact finite
  independent stage check and retained-instance verification using
  existing single universal elimination; structural finite lemma
  supplied, no claim of full primitive kernel equivalence derivation.
  Signed patterns abstain from monotone optimizer. All original
  primitive opcodes and inference rules preserved. No new specialized
  optimization backend.
- **New:** content-named reusable ordinary recipe record, versioned
  experiment/checker; not yet a self-generated V126 proof-register
  procedure or general symbolic agenda action.

## V141 additions
- **New supplied:** typed construction action catalogue and two input
  interfaces, stable DAG cost queue, type compatibility, bounded
  observational dedup, cost/trial/register/queue caps. The agenda
  finds compositions from training truth tables rather than fixed
  V140 slots. Comparison roots are manually formulated existing
  membership/cardinality expressions; action vocabulary and root
  decomposition not learned. Distilled reachable ordinary register
  programs content-named and typed; not integrated V130 proof agenda.
- **New supplied:** generic two-direction finite nested quantifier
  transport checker (guarded range/collect/image, ordinary
  inclusion-witness queries and duality). Finite semantic source law
  supplied, not whole proof-kernel inference. Reject mismatched
  signatures and unsupported mixed logic. Complement transport for
  minimum hitting objective reuses old max optimizer (no new backend).
- **New supplied:** frozen paid-use workloads, three paired repeats,
  conservative training-only threshold over observed total cost
  including construction and independent replay. Both gates abstain
  at all measured thresholds. Learning/search cost reported separately;
  not a learned complete-solve cost policy.

### V142
Resumable wrapper uses unchanged V141 elementary construction actions,
types and verifier. Fragment mining is connected backwards slices,
3–5 action nodes, at most 3 typed boundary inputs, support in 2 distinct
previously checked programs, cap 2; prefer a nonterminal name then
rank by saved action occurrences and arity with stable identity ties.
These are explicit experiment settings, not learned optimal policies.
The fixture freezes fresh parameter instances, not unseen source
languages. Terminal names can change ordering and add branching.
Search limits and cache key schema are explicit engineering controls.

### V143
Hierarchy mining uses previous intermediate names and connected
3–5-surface-node slices with at most 3 inputs, 2 distinct checked
source programs, cap 1. Hand-designed finite policy language:
untried/starvation urgency, recent checked improvement,
queue pressure bucket of 1024, spent trials, stable index tie;
pause after checked result, all available lanes visited, 512
minimum trials, patience candidates 4/8/16 and fairness 2/4.
128-trial slices, bounded retained independent lanes. These are
explicit study controls; the finite engine minimum selects among
them on prior traces. No hard-coded held-out task identifier,
target row set, expected program, or specialized operation.

### V144
Five fixed purchase portfolios, all with independent primitive
fallback. Hand-designed signature/arity/syntax presence features
and exact compatibility, three feature distances, fees 0/128/512,
rank-first cost tuple, stable tie, prior cohort leave-one-out
calibration, V143 pause settings. The engine selects a model and
portfolio by ordinary terms on measured records. No source
identifier/expected goal/support set given to selection. Fixed
pilot and held-out budgets and secondary hard batch disclosed.

## V145

No new T primitive, typed construction action, inference rule, target
support family, target program or held-out name. Explicit probe cap
512, quantum 128, use existing RR pause and optional lanes; skip only
on independently replayed exact family in all contexts, unknown opens
names. This is a manually chosen general policy, not a discovered
optimal policy. Diagnostic uses ordinary inclusion/comprehension and
existing proof transport. Generic resumed max search mirrors the
existing algorithm (same bit-mask packing bound and ordering); this
is deliberate control-state retention, not a new mathematical operation.
The wrapper's objective shape restriction and 100k node limit remain.

## V146

New explicit implementation interfaces: descriptor row schema,
registered capability adapters term/represent/proof/optimize,
bounded atomic task emission, readiness and lexicographic selection
(last dispatch, creation order, ID), explicit disjoint-claim
batch objective, finite scope/depth. These are general host/control
choices, not new elementary T operations, proof rules or learned
policies. Workflow templates supplied as ordinary finite data; no
target program/support/witness. Resource claims prescribed in fixture,
not inferred runtime mutexes. Existing primitive and named agendas
and proof/solve code reused without modifications. No discovered task
names or semantic task equivalence yet.

## V147

Explicit host adapter boundary for lane search, proof result commit,
and negative cache-prefix integration; ordinary symbolic term tasks
compute existing RR/adaptive choice, proof emission and group scope
allocation. Prior mathematical operations, proof checkers, registry
names and optimiser unchanged. New generic manually specified prefix
window 32/only completed exact negative; no case-specific primitive,
target supports or new learned names. Group selector least-spent
active scope, not a learned optimal controller. Structural descriptor
includes ordered cohort and expanded primitive program. Future
strategy discovery must treat these templates as transformable data.

## V148
Host supplies typed input roles, ten generic relational composition
templates in ordinary T, trace extraction objective, flags, search and
sampling caps, and exact cached-negative grant gate/window/commit.
No prefix query in synthesis alphabet or labels from manual fusions.
Only discovered name contributes the proposed relation; exact old
negative evidence remains necessary. Task-name store reuses old
structural tools, not yet one unified representation/meta search.

## V149
Objective proposal schema is equality grouping plus leading/trailing
maximal runs; host supplies observation projection (proof disposition
or terminal task status), finite windows, support and synthesis bounds.
No explicit candidate expression or particular problem IDs in
learned name. Primary safe commit adapter eligibility, hypothetical
64-exposure horizon, fixed prefix floor 3, historic timing calibration
are manually specified. Name discovery is separate from activation.
Symbolic policy minimum separately validated, not source of primary
frozen policy. Actual old exact guard and proof kernel unchanged.

## V150
Pure-work registrations: exact cohort/expanded descriptor and primitive
program, exact lane registry/surface typed program. Scope bindings
and immutable contexts supplied by host; prior guard/commit logic
retained. Generic WorkEvidence ledger accepts other trusted pure
operations, not automatically inferred purity. Warm primary policy,
local floor, named query unchanged. Cold time checkpoints, historical
rate/prior acquisition estimate and 1/64 workload scenarios are
explicit assumptions. Screen before synthesis; learning objective
uses existing generic leading-run extraction, not arbitrary goals.

## V151
Generic finite typed structural arena and exact operand-reference cache
are trusted representation infrastructure, not learned primitives. Arena
cap 32768 and per-lane candidate reference limit 4096 are explicit
resource limits. Scoped evidence registrations and V149 policy unchanged.
Legacy candidate syntax is a tree of encoded lists and string leaves;
the adapter seals it once and rechecks the live wire at use. No new
mathematical or control operators; ordinary terms consume portable
evidence and actual checked task dependencies as before.

## V152
Generic task reference hooks, canonical tuple/set composition, original
codec byte cache, static validation memo, live row projection, and
fixed-field descriptor templates are trusted representation machinery.
Explicit node/alias cap 32768 each, 4 MiB retained encoded bytes (not
total memory limit), up to eight live lane template keys. Template
construction uses the existing ordinary allocation and obligation
queries from exact fixed policy/force variables; activation, name,
literal fusion guard, proof checking and trial budgets unchanged.
No new task-specific mathematical primitive or selection rule.

## V153
The trusted evaluator wrapper uses existing T._Gen code, finite elementary
purity whitelist, exact lexical inputs, typed observational value keys,
explicit region/count caps, and original fallbacks. Initial region
boundary syntax size >=5 in binder bodies plus existing CACHED boundaries;
coarse alternative selects existing binder nodes without scalar wrappers.
Neither is a discovered operation or an automatically calibrated cost
policy. Existing mathematical/naming/control/proof rules unchanged.
New independent task workflow and quad residue-band problem frozen before
first coarse result; fixed exposure sweep is descriptive, not a threshold
fitted into engine decisions.

## V154 accounting

New supplied mechanism: bounded actual region observations; exact name
identity and dependency validation; measured repeat-cost minus key-cost
ranking, invocation support, containment dominance, name capacity 4,
finite prefix lengths (4 in controlled samples, 24 in lane runs),
and isolated pair of meta tasks. These are generic experimental controls,
not learned structures or mathematical rules. Selected permission is
exact syntax only, no scope widening or unsafe name-based result truth.
No fitted per-problem thresholds. Supplied projection composition is an
experimental control explicitly not acquired by the engine.

## V155 accounting

Supplied finite grammar: lexical var/param access followed by literal
int index paths; prefix dominance; fresh abstraction and exact
capture-avoiding expansion. Exact tuple/index runtime guards and
tagged fallback. 512 factor attempts/plans, 64 path and 2048 node caps,
V154 prefix/horizon and rank selection unchanged. No hand-coded row
schema, arithmetic pattern, new mathematical operation or learned
selection policy. Semantic simplification control is supplied and
not acquired. Cover uses existing ordinary T operations; it is not
a new dispatched capability.

## V163 additions (declared)

Opt-in `preference_learning.py`: four-column acquisition row schema (general learner supports 2–8 numeric columns; column 0 unique identity; declared positive denominator columns); bounded scalar grammar of field access, negation, add/subtract/multiply/exact rational division; expression size, deterministic enumeration order, maximum number of keys equal to width; finite lexicographic preference reconstruction by resolving the most still-unresolved comparisons with no reversal, then favoring shorter syntax and candidate index; supplied identity as final tie breaker for unseen ties; canonical definition digest and independent literal guards. These are host-supplied generic mechanisms and evidence standards, not discovered primitives. The chosen expressions and composition are acquired from actual trace obligations. No new T operation, mathematical proof rule, domain-specific heuristic, or change to V162 offer generation, branch or certificate law. Controller installs named decision expression for root/local/source calls. Teacher labels encode previous policy choices, not actual benefit; no endogenous discovery of objective/grammar/cost/thresholds. Learning population uses the existing T capability, but is not yet a jointly scheduled competing evidence task. No durable resume across processes or generalized strategy synthesis.

## V164 additions (declared)

Opt-in `outcome_learning.py`: supplied deterministic replay/intervention adapter at an existing root choice boundary; fingerprint of accessible task/ledger/frontier state, rejecting unequal signatures or action prefixes; bounded acquisition of first two nontrivial root opportunities and up to three alternatives in ascending ID per training problem; fixed V163 continuation, same per-run inherited caps, no live fork adoption; checked final interval width, then continuation proxy objective; ties abstain; lexicographic weighted mistaken-gap/equal-gap-work/mistake loss, syntax and index tie-break; previous 80-component V163 grammar and bounded one/two key candidate composition (6400), final row ID fallback, exact T evaluation/selection and independent literal enumeration. Supplied state instrumentation and regret objective are not automatically generated. No new T primitive, mathematical proof law, offer generator or representation. The engine selects the actual key components from measured preference constraints; it does not acquire its own sampling strategy or full value/cost measure. Separate charged offline restarted exploration, not free live lookahead. No broad generalization or G2 claim.

## V165 additions

- Four supplied roles: nominal dispatch, predicted gain, positive predicted cost, projected upper. Structural checker is conservative, only certifies invariance against nominal recoding, not units or decision quality. Bounded inherited scalar grammar and one/two component cap; conservative tie loss and outside-dispatch minimum ID, fixed training/transfer and deterministic control conditions.

## V166 additions

- Supplied dispatch role adapter, context strata, empirical coverage minimum of two distinct recorded strict-comparison signatures, same V165 bounded scalar grammar/objective, explicit fallback to V163 only among survivors, fixed source/local sampling budget and transfer/control schedule. Not proof of relevance or statistical support; no role-specific preferred action supplied.

## V167 additions

- Supplied eight live quantitative state fields and unit/positivity annotation, bounded depth-one threshold grammar, midpoints from observed data, minimum two distinct task labels per leaf, single-key V165 component per leaf, fixed horizons/cases/sampling, conservative tie loss and explicit V163 tie fallback; no specific explanatory feature or threshold supplied. Root learned comparisons unguarded in both state and uniform arms. Allocated extra-budget control excludes meta and external verification costs.

## V168 additions
Assistant supplies same-horizon four-band sampling, fixed V163 suffix and intervention order, training/validation/test populations, dimension bases of action fields, depth-one grammar and lexicographic objective, at-least-two within-case crossings in both train and validation, nonregression/strict-improvement gate and budget control. Action units are formal independently rescalable dimensions, not discovered meaning. Engine computes actual state/checked outcomes, eligible support, empirical optimum, frozen gate and all named choices; no new mathematical procedure, autonomous unit discovery, statistical confidence or causal guarantee.

## V169 additions
Assistant supplies fixed V168 pair, discrete 18-slot cap, four-quarter design, direct-action relevance predicate (distinct semantic sets and dispatch), baseline V163 suffix, full-query reservation, round-robin schedule, neutral stopping threshold (4 strict direct, 2 surveyed crossing cases), comparison arm ordering and test cases. Engine computes named minimizers, actual dispatch, selected menu indices using T, exact measured outcomes, paid and allocated costs, coverage and stop certificate. Observation differing in only score but not dispatch is irrelevant to this local comparison; no new theorem about global information value, no calibration or generalization guarantee. Original V168 gate unchanged and candidate remains rejected.

## V170 additions
Assistant supplies operational envelope proof, supported exact guard shape, existing V163 continuation, frozen V168 hypotheses, 32000 prefix encumbered cap, four menus, stop before cover, pair/higher-arity packing argument, 4 exposed + 8 prospective seeded synthetic acquisitions and four prospective transfer controls. Engine computes actual frontier and disjoint pack data, ceiling, T guard feasibility query, semantic dispatch sets, witnessed or certified-excluded result, unresolved reason and checked terminal proofs. No automatically discovered transition invariant or theorem, no assumption that raw upper is monotone on general hypergraphs, no candidate promotion or statistical confidence. Costs include abandoned reserves conservatively while reporting meta CPU separately.

## V171
Supplied: hypergraph component separation/union lemma, deterministic partition discovery, exact table witness recovery; interval threshold obligation schema, disjoint-edge pack upper and feasible deletion lower, weighted cover target exclusion/guarantee with exact identity, fixed tie rule, V166 fallback. These are hand-coded mathematical/control adapters using existing T term population and certificate workers, not autonomous induction. Meta operations are reported separately from inherited proxy; witness recovery checks charged. Synthetic scale/structure generator and fixed caps/seeds are supplied experimental choices, no task-specific solver hints.

## V172
Supplied: conditional separator theorem and independent certificate schema/checker; primal adjacency, limited greedy degree/immediate split search (width 3), incidence-color refinement and exact bounded permutations (64), exact transport and assignment enumeration, fixed route affordability and structural replay proxy, planning charge cap, T maximum over checked assignment sums, reuse only exact normalized positional identity after explicit mapping. This is host mathematical design, not autonomous theorem induction or a learned separator. Synthetic problem generators, shared enlarged table/root budgets, seeds and ablation matrix are explicitly supplied. Meta charge counts selected operations only, not CPU instructions.

## V173
Supplied: conditional partial-upper proof checker and proof intersection, disjoint packing / witnessed greedy local intervals, bounded discovery top-six pass, exact positional-first mapping with invariant bucket gate and capped optional canonicalization, explicit dominance rule and possible-progress acquisition score (not a predicted result), conservative work reservation and fallback, charged scheduler/structural scans, full/all-uncertain and always-canonical ablations. Not autonomously induced; exact tables/search workers unchanged. Benchmark families, caps, seeds, and limits explicit. Work proxy counts selected operations, not instruction-level CPU.
