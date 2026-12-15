# V121 · proof-producing equivalent representations

15 December 2026. Development checkpoint based on delivered V120. Direction: mathematics, symbolic transformations, information requirements and cost should become objects on which the same Psolver engine operates. V120 learns ordered-ring implication schemes; V121 learns typed equalities that can change representations inside a checked proof and searches for a cheaper equivalent form. Implementation and exposed experiments by ChatGPT; no held-out problem sets read or used.

## What changed

- **`psolve/equivalence.py`: exact equality certificates.** A rational-polynomial equality is checked as the identity r(Q)=sum m_i*r(P_i), where P_i are explicitly established equalities, r is RHS-LHS, and m_i are exact polynomial multipliers (signed, unlike inequalities). Zero premises are supported for unconditional polynomial identities. The supplied generator tries exact rational span coefficients or a single polynomial quotient. The checker shares V120's bounded polynomial normalizer and verifies identity, types and premise links without calling generator, learner or library. A previously established equality can also be used directly by congruence.
- **Joint abstraction and reuse.** V120's anti-unifier now accepts a typed statement vocabulary; V121 uses the same traversal and repeated-hole matching for equality. Observations are checked equality proof programs. Compatible premise alignments are tried within bounds, and reordering or reversing identical equality evidence is not another observation. A scheme explicitly lists universally quantified rational holes, optional equality hypotheses, conclusion, and certificate. Discover proof or record a bounded counterexample; no failed conjecture is stored as an axiom. Content-addressed names and portable generated applicability terms support subsequent use. Two examples are evidence for generating candidates, not a universal proof.
- **Proof-producing substitution/congruence.** A legal rewrite selects a path into a binder-free numeric comparison (eq/ne/le/lt), matches its subterm to one side of an actual certified equality, replaces it by the other side, and reconstructs the same surrounding comparison. The portable proof step links the source comparison, equality premises and type evidence; replay reconstructs the occurrence and checks the equality identity or explicit equality fact. No arbitrary substitution or capture under binders; malformed paths, missing equality facts and changed certificates are rejected. Both logical and algebraic steps can coexist in the same proof DAG. Zero-premise equality steps have no source index; existing replay/extraction supports these roots without inventing assumptions.
- **Domain-derived types.** V120's explicit rational sort declarations remain. Established membership in a declared integer domain now supplies exact numeric sort evidence for equality, congruence and V120 inequalities. Derived membership can be obtained by ordinary logical actions and used in later arithmetic. Missing sort links are rejected by replay; a generic set membership, real domain or numeric-looking object is not enough. The integer-domain membership evaluator now enforces exact integer-valued int/Fraction and bounds rather than relying on Python iterator equality (which accepted booleans/inexact floats). This is an intentional semantic tightening; unbounded membership becomes a direct typed test. Existing typed upper-bound member declarations remain.
- **Ordinary proof synthesis.** `Grammar` can carry certified rewrite schemes, an explicit pool of requested equation candidates, optional direct equality congruence, and a rewrite mode. A candidate equation is a request to construct a proof, not an asserted fact. The same existential dependent-program space contains old rules/macros, V120 lemmas and V121 actions. Learned rewrite applicability is a generated ordinary set-of query over concrete occurrence sites, orientations and equality premise indices, with exact residual checks of repeated holes, formula, type and condition evidence. `algebra_typed` records V120 implication steps using additional established membership sort links; the original algebra proofs remain replayable without alteration. Requirements extraction re-poses derived arithmetic/equality/type facts as ordinary fact goals.
- **Representation cost.** A symbolic expression's supplied cost is its number of syntax-tree nodes. A rule is a universally decreasing simplification if its oriented target has fewer nodes and no hole occurs more often there; this suffices for all allowed substitution sizes. Neutral or expanding *certified* directions are available under explicit explore mode, provided all needed holes can bind from source and equality hypotheses. They are not treated as false just for increasing cost. `optimize` adds a requested reflexive identity, searches through the ordinary legal proof-program domain and constructs an ordinary minimum term for the right-hand expression of reached equalities whose left-hand expression is the original. It then obtains an ordinary existential witness at that cost, replays its path and extracts the checked equality proof. The minimum is only over the specified grammar and depth if the domain was fully traversed; budget exhaustion reports unresolved. The first successful witness is BFS-ordered, not a general minimum weighted proof-cost solution.
- **Self-application and deployment.** Explicit `LearningCatalog` observes verified equality programs including those generated by the optimizer, then retains new certified schemes for subsequent optimization calls. Default engine configuration is unchanged unless the new catalog or grammar is requested. `PSOLVE_REWRITE_LIBRARY` loads portable certified schemes alongside the V119 and V120 catalogs. The ordinary integer-set solver can rewrite an established comparison so that a previously learned inequality lemma becomes applicable, and finish with the existing V117 bound witness/checker; previous fallbacks remain.

## Exposed evidence

Python 3.12.16, NumPy installed, OR-Tools absent. 84 focused tests passed (70 inherited and 14 new). No full 20-problem 60s benchmark, full M1 k=25, CP-SAT, Qwen or genuine held-out evaluation.

### Learned equality schemes

Six schemes in the exported catalog. All proved over exact rational hole values. Training used deliberate structural variations rather than only identical syntax with renamed variables. The first round's four examples included factoring and additive-zero identities; cross-family pairs produced four unproved generalizations and were not promoted. An additional two rounds expose neutral equivalence/cancellation and conditional equality.

| Learned equation | Hypotheses | Automatically simplifying? |
|---|---|---|
| a*b+a*c = a*(b+c) | none | yes |
| a+0 = a | none | yes |
| a*b+a*0 = a*b | none | yes; learned from engine-generated representation proofs |
| a+b = b+a | none | no; neutral alternative permitted in explore mode |
| a+(-a) = 0 | none | yes |
| a*c = b*c | a=b | no universal cost orientation; either bindable direction in explore mode |

The third equation is learned from two actual proofs synthesized by the representation optimizer using the first two rules. The respective original expressions use a pair of fresh variables and a pair of compound polynomials. A subsequent novel transfer uses a rational offset and polynomial parameter.

| Fresh expression (A+1/3)*(B*B)+(A+1/3)*0 | Initial node cost | Minimum within depth | Witness path length |
|---|---:|---:|---:|
| First pair of schemes, depth 2 | 13 | 9 | 2 |
| First pair of schemes, depth 3 | 13 | 7 | 3 |
| Combined second-round scheme alone, depth 2 | 13 | 7 | 2 |

Depth includes a checked reflexive equality root. The later scheme permits the same cheaper representation with one rewrite rather than two. These are exact minima over the bounded grammar, not global algebraic complexity minima.

A neutral alternative may be necessary to expose a useful reduction. Starting expression (-A)+A costs 4 nodes. In simplification-only mode the minimum reached cost is still 4 at depth 3. In explore mode the learned commutativity equation enables the cancellation scheme, giving a checked zero expression with cost 1 at depth 3. A maximum-1-state control reports budget_exhausted, never a false optimum. Conditional learned equality a*c=b*c is usable only under the actual equality a=b; both directions carry signed exact multipliers and the missing-premise control does not prove the target.

### Types and prior solver bridge

A named integer-membership assumption must first be unwrapped before V120's learned transitivity can act on three previously untyped comparison atoms. At depth 1 no program; at depth 2 ordinary logical unname plus typed algebra yields a proof linking both inequality premises and three integer-membership facts. Removing a type link breaks independent replay. Tests reject untyped atoms, membership in an arbitrary object set or real domain, inexact float/bool values in the integer space, and rewrites under binders.

Actual integer-set control: every member x satisfies x<=x*x+0 and x*x<=7. V120's learned transitivity requires exact equality of the intermediate expression; the old grammar cannot prove an affine upper-bound certificate because x*x+0 and x*x are structurally different. V121's learned zero-removal rule changes the first established inequality to x<=x*x, enabling V120 transitivity. The resulting certificate x<=7 uses four logical steps, one rewrite step and one algebra step. Existing V117 witness checker verifies bound 7 under original assumptions.

| Catalog / grammar | Result | Actions / checked states |
|---|---|---|
| V120 lemmas | no program within depth 8 | — / 9 |
| V120 lemmas + V121 rewrites | proved bound 7 | 6 / 13 |

With all three saved catalogs explicitly loaded in the ordinary SetReduction, size 2 is true (finite oracle witness {1,2}), size 3 false (no witness in 1..7). Evidence records one V121 rewrite and one V120 lemma action for both. V119 macros are loaded but not selected on this control. This demonstrates a new certificate route; legacy fallbacks may solve these examples too. Bound 7 is not tight (all valid members are 1 or 2).

### Replay and regression

Independent replay of the exported V121 experiment verifies 6 schemes, 33 serialized proof-program occurrences, 12 synthesis queries, 7 minimum queries, 7 representation witness queries, 4 bound-certificate occurrences, and 8 concrete counterexample query witnesses. Counts include repeated proof occurrences in result and certificate records. Both interpreters and the ordinary witness engine recheck the queries. Unit controls disable discovery and learned instantiation while a transported proof is replayed. A separate backwards-compatibility run replays transported V120 experiment evidence (4 lemmas, 32 proof occurrences, 22 synthesis queries, 4 bound certificates, 11 counterexamples) under V121, including old grammar data.

60 unchanged small requests, nominal 2s cap, compared to V120's final both-library run. With inherited V119 and V120 catalogs only: 48 done, 10 timeout, 2 errors; 48/48 jointly completed answers agree. With all three catalogs: 49 done, 9 timeout, 2 errors; 48/48 jointly completed answers agree. C11 cap 4 completed (previous timeout had same partial answer 4); O07 cap 4 varied in nondecisive timeout partial value. This is not attributable performance evidence, given timing noise. The 2 error cases are inherited direct real-domain enumeration. Exact status/value differences in regression_summary.json. The final changes after experiments only refactor shared anti-unification and add tests/evidence (no change in inference definitions or library names).

## Scope and decisions

- Supplied exact ring and congruence semantics, equality-ideal certificate, integer membership typing rule, finite candidate enumeration and cost function; learned concrete patterns, orientation eligibility, named equivalences and combined rules. The engine does not discover its own foundational calculus. Equality is rational-polynomial only, with +,-,neg,* and exact rational literals; no division, powers, general congruence under binders, extensional set equality, induction, equality saturation or complete ideal membership. Numeric sort inference only from established integer membership or earlier explicit declarations. No implicit real/floating arithmetic.
- Limits inherited from V120 exact polynomial normalization (degree <=8, <=128 monomials, <=256 term nodes, 8 holes); equality hypotheses <=4, at most 128 observed pairs and up to 24 premise alignments, catalog 16, explicit equation pool 16, operand products 16,384, rewrite sites 4096, standard program-state/edge/depth limits. Discovery tries constant-span and one divisor only. Unproved schemes stay unpromoted; finite counterexamples can refute but not certify. Sorting and matching are structural, not AC matching or semantic congruence closure. Term cost is a syntax-tree node count, not execution time; default simplify orientation is deliberately conservative. Explore mode can expand and may exhaust the bounded search. The minimum traversal is exhaustive only within the supplied grammar/depth/budgets. Witness checked counts do not include the preceding minimum scan, so they are not total cost.
- Learning is explicit session-local feedback, with source proofs required and independent certificates. No universal cost-optimal candidate ranking, proof DAG compression across alternatives, automatic lemma induction across arbitrary logical contexts, hidden worker promotion, or benchmark throughput claim. Generic equality training currently uses only equality premises and explicit numeric declarations; membership-based types still work for application/proof construction. Direct equation candidates are explicitly supplied by grammar (the optimizer requests reflexivity); not a complete goal-directed equational prover.
- Previous GitHub write was denied. Standalone checkpoint under versions/V121; historical archives unchanged.

## Reproduce

From extracted root enter versions/V121. Python and NumPy:

```sh
python -m unittest discover -s tests -p 'test_*.py' -v
PYTHONPATH=. python tests/equivalence_experiment.py > runs/v121_development/equivalence_experiment.json
PYTHONPATH=. python tests/replay_equivalence_experiment.py runs/v121_development/equivalence_experiment.json
PYTHONPATH=. python tests/replay_lemma_experiment.py runs/v121_development/v120_lemma_experiment.json
PSOLVE_SYMBOLIC_LIBRARY="$PWD/runs/v121_development/v119_promoted_library.json" \
PSOLVE_LEMMA_LIBRARY="$PWD/runs/v121_development/v120_promoted_lemmas.json" \
PSOLVE_REWRITE_LIBRARY="$PWD/runs/v121_development/promoted_rewrites.json" \
PYTHONPATH=. python tests/small_regression.py
sha256sum -c runs/v121_development/FROZEN_SHA256.txt
```

The manifest freezes included source/tests/evidence. Re-running experiments into their included paths changes the respective hashes.

## Proposed next milestone

Build a proof-carrying *equivalence-class representation* for symbolic objects, so the engine need not repeatedly enumerate separately equivalent fact trees. Use exact congruence closure/equality saturation within typed, bounded scopes, retain explanations for replay, and extract alternatives under multiple explicit costs (expression size, proof complexity, evaluation cost and information requirements). This is the next bridge from searching individual representation changes towards learning and choosing a shared language of representations. Assess on a separately prepared new-family evaluation.
