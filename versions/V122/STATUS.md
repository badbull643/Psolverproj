# V122 · proof-carrying equivalence classes

15 December 2026. Development checkpoint based on delivered V121. Direction: make mathematical knowledge, representations, information requirements and operations accessible to the same engine. This milestone moves from separate concrete rewrite trees to typed classes of certified equivalent expressions. Implementation and exposed experiments by ChatGPT; no hidden or externally held-out problem sets read.

## What changed

- **`psolve/egraph.py`: shared typed e-classes.** Intern exact rational-polynomial expression witnesses and store operator e-nodes keyed by canonical child class IDs. Union-find tracks the equivalence partition, rebuilding propagates proven child equalities to parent congruence. Matching visits one witness per canonical e-node rather than every Cartesian product of child representations; concrete aliases may be retained for explanations. Only typed, established equality premises or checked rule instances can merge classes. Distinct classes mean no equality established, not mathematical inequality.
- **Proof-carrying unions.** Every successful class merge has an explicit earlier equality fact proven by the existing V121 equation and congruence kernel. Congruence builds a proof of reflexivity followed by linked replacements of child expressions. An explanation forest records merge endpoints and proof references; symmetry and transitivity are reconstructed using exact polynomial identity certificates. Extracted representations use child-level explanation composition and cache repeated subproofs, avoiding enumeration of all complete expression trees. Final proof-program dependency DAGs are sliced and independently replayed. No new trusted axiom or equality-saturation kernel rule.
- **Class-aware learned matching.** V121 certified rewrite schemes match against all canonical e-nodes in a class. Repeated metavariables require the same *proven class*, not identical syntax. The generated concrete instance is reconstructed from chosen typed representatives and its match verified by congruence; V121 verifies the actual equality certificate. Conditional equality hypotheses are matched against established same-class expressions, with concrete equality explanations linked before a rule instance. Both simplifying and explicitly exploratory bindable directions are supported; resource limits and unsupported polynomial instances can leave the graph incomplete.
- **Portable graph evidence.** A snapshot contains the original typed context, concrete witness nodes with children, canonical e-nodes and full class member lists, merge references, and the shared verified proof DAG. `verify_snapshot` independently replays the DAG and reconstructs the partition from linked equality facts, checks child consistency and canonical signature coverage, and rejects forged merges, child links or class memberships. It checks soundness of every union, not a claim of saturation completeness.
- **Multi-objective extraction and information.** Frontier relaxation composes child-class choices into parent expressions, retaining nondominated candidates under expression node count, supplied arithmetic-operation work cost (+,-,neg cost 1, multiplication cost 4, atoms cost 0), and subset inclusion of distinct free numeric symbols. Neutral and cyclic classes can be represented; every expression node has positive node cost, and iteration/candidate/frontier limits are explicit. A filter on available typed symbols supports extracting a form expressible with known information. This is syntactic dependency analysis over proved representations, not a proof of minimum semantic information or measured operation runtime. Proof steps are separately reported, not optimized in this milestone.
- **The engine searches the representation space.** New ordinary finite domain `dom_equivalent_forms` builds a bounded graph from portable context, seed, library, mode and limits, and exposes recorded frontier rows. An ordinary minimum term selects the requested size/work/information cost, and an ordinary existential witness query returns a minimizing row from that domain. Selected form is independently certified by an extracted equality program. The report includes graph/extraction status, chosen score, complete recorded candidate rows, proof and graph snapshot. The minimum is exact over these rows; not global algebraic optimality. A partial graph can still prove an extracted representation but is visibly resource-limited. No proof asserted when extraction or explanation exhausts its budget.
- **Existing symbolic solver integration.** Optional `Grammar(shared=True)` uses shared normalization instead of the individual rewrite/congruence actions, for established binder-free numeric comparisons. Each offered action constructs and replays a local proof under the exact reached fact set. Flattening expands the local proof into existing V121 kernel steps and remaps all premise links; no unchecked graph conclusions in exported programs. It can enable previous learned V120 inequality lemmas and V117 bound certificates. `PSOLVE_SHARED_REPRESENTATIONS=1` enables it alongside the explicit previous catalogs; default is unchanged. Outer synthesis states are still exact structural fact sets, not globally quotient-merged by semantic equivalence, so depth/path semantics are retained.
- **Feedback into learning.** V121 learner can observe equality proofs extracted from shared classes. Here two graph-generated proofs of a difference being zero under a local equality become a newly certified conditional subtraction scheme. The next solve can use that scheme directly without the original congruence/cancellation discovery path. Exported catalog combines 6 prior schemes and 3 newly certified schemes. No hidden cross-worker promotion.

## Exposed development evidence

Python 3.12.16; NumPy present, OR-Tools absent. 96 focused tests passed, 84 inherited + 12 new. Backwards-compatibility run replays the entire transported V121 experiment (6 schemes, 33 proof occurrences, 12 synthesis queries, 7 minimum queries, 7 representation witnesses, 4 bound certificates, 8 counterexamples). No full 20-problem 60s benchmark, CP-SAT, M1 k=25, Qwen or genuine held-out evaluation.

### Class matching and class sharing

Given typed equality a=b, a-b does not match the V121 syntactic a-a cancellation pattern. At depth 2 the old direct-rewrite optimizer retains a three-node expression. V122 binds both occurrences to the same proven class, reconstructs a-a by congruence, learns a-b=0 under a=b, and extracts a one-node representation. Removing the equality hypothesis leaves cost 3; the class split is not evidence of mathematical inequality. A separate three-atom equality chain a=b, b=c proves a*c=b*b by congruence. A nonrepresentative-enode control uses p=a*b, q=a*c: the class-aware matcher sees the multiplication witnesses even when p and q are the cheapest concrete representatives, so an allowed-symbol extraction can produce a*(b+c).

Eight repeated occurrences of a+0 in a balanced addition tree:

| Configuration | Result |
|---|---|
| V121 concrete path optimizer, depth 3, max 64 states | budget_exhausted |
| V122 shared graph, simplify, default budgets | certified expression from 31 nodes down to 15; 6 canonical e-nodes, 5 classes, 1 union, 10 generated kernel proof steps (including extraction) |

The selected proof reconstructs all occurrences by reuse of child equalities. A smaller two-occurrence control completes in both systems with the same node cost. Graph nodes, tree-proof search states, action depth and certificate steps are different units; this is a sharing mechanism demonstration, not a general runtime speed claim.

### Alternative costs and information

Training from two checked identities with structurally different subterms certifies 3*a=(a+a)+a. Both expressions are represented in the same class and retained in the Pareto frontier.

| Objective | Selected form | Size | Supplied work | Distinct numeric symbols |
|---|---|---:|---:|---:|
| size | 3*a | 3 | 4 | 1 |
| work | (a+a)+a | 5 | 2 | 1 |
| information | 3*a (tie) | 3 | 4 | 1 |

When a=b, a requested representation of b with only a available returns a, with a checkable equality explanation. The cancellation case a-b under a=b returns zero with no free numeric symbols. Without relevant equality evidence, an unavailable-symbol filter may have no candidate; this is a bounded frontier failure, not impossibility of further mathematical reformulation. Match-budget exhaustion produces a verified but explicitly incomplete result if possible; insufficient initial node budget returns budget_exhausted.

### Learning, structural transfer, and old solver bridge

Two actual optimizer-generated equalities (a-b=0 under a=b, and one over compound polynomials) become a new learned conditional scheme under rational hole quantification. It is independently certified by V121's ideal calculus and transfers to fresh parameter expressions; no reliance on graph state in replay. The new combined catalog contains 9 certified schemes (6 V121 + multiplication/addition alternative, difference cancellation, conditional difference cancellation).

Three separately recorded designed transfer controls are excluded from the learner observations: rational-offset repeated expression, equality-defined products with available-symbol restriction, and conditional zero over polynomials. Their chosen equalities were also differentially evaluated on 5, 93, and 3 consistent exact integer assignments, respectively. This supplements formal proof replay; they are exposed, constructed families, not genuinely independent held-out problems.

Integer-set control: every member x satisfies x<=x*x+0+0 and x*x<=7. The V121 library and V120 transitivity can prove loose upper bound 7 after two individually selected zero-removal actions; shared classes perform a combined representation change in one outer action.

| Configuration | Actions | Kernel steps | Verified bound |
|---|---:|---:|---:|
| V121 direct rewrites + V120 lemmas | 7 | 7 | 7 |
| V122 shared normalization + V120 lemmas | 6 | 10 | 7 |

Shared actions are not atomic proof steps: the shared route uses a longer expanded certificate in this tiny control. The ordinary SetReduction with all catalogs and shared mode enabled decides size 2 true (finite oracle witness {1,2}) and size 3 false (no witness in 1..7); actual traces record one shared action and at least one learned lemma. Bound 7 is loose; the original condition is checked after narrowing. No claim that legacy fallback could not solve the example.

### Replay and regression

Independent evidence replay verifies 9 equation schemes, 34 proof-program occurrences, 16 shared graph snapshots with 29 class union references and 68 shared proof steps, 15 frontier-minimum queries and 15 frontier witness queries, 2 V121 minimum queries, 6 synthesis queries, 6 bound-certificate occurrences and 4 concrete counterexample queries. Both ordinary term evaluators and the witness engine recheck portable queries. Unit controls disable discovery and saturation during replay of saved class explanations and reject tampered partition/union/child data. Counts include repeated serialized occurrences in proof/evidence records.

60 unchanged exposed small requests at nominal 2s cap. Baseline V121 final all-library report: 49 done, 9 timeout, 2 errors. With inherited catalogs and shared mode: 49 done, 9 timeout, 2 errors; 49/49 jointly completed values agree. With the newly promoted 9-scheme catalog and shared mode: 48 done, 10 timeout, 2 errors; 48/48 jointly completed values agree. C11 cap 4 regressed from completed value 4 to timeout with partial value 4. The additional timeout is material, though causation is not established; the enlarged catalog can increase matching cost. The two errors are inherited real-domain enumeration cases; nondecisive timeout partial changes are retained in report. These are timing-sensitive controls, not evidence of speedup or held-out generalization.

## Scope and decisions

- Supplied union-find, typed e-node hashing, explanation forest, congruence rebuild, class matching, orientation policies, dominance/extraction relaxations, and work weights. Learned equations/patterns come from checked evidence; class equivalences are computed only with existing exact arithmetic and congruence. No new trusted theorem rule. No complete SMT/equality saturation for all mathematics, arithmetic beyond V121's exact rational-polynomial fragment, binder-aware equivalence or branching on unproved equality.
- Default standalone graph limits: 6 saturation rounds, 192 concrete witness nodes (canonical e-nodes may be fewer), 24,000 match-check invocations, 2,048 generated proof steps, 24 frontier choices per class, 48 extraction rounds, 20,000 extraction candidates. Shared solver action uses smaller explicit limits (4 rounds, 96 witness nodes, 8,000 matches, 1,024 proof steps, 12 frontier, 24 extraction rounds, 8,000 candidates). Inherited 256 expression nodes, degree 8, 128 monomials, 8 holes, 4 premises and 16 active schemes. Proof generation and explanation extraction can separately fail or truncate, openly labelled.
- Pattern matching walks a finite snapshot of canonical e-nodes; distinct concrete aliases may be interned to certify matches. Conditional rules require representable equalities rather than arbitrary theorem proving for guards. A saturation fixed point is relative to the admitted directions, fragment, typed context and this bounded algorithm, not mathematical completeness. Extra canonicalization outside proof is not assumed.
- The frontier is computed by bounded Pareto relaxation, with exact cost selection over recorded candidate rows. Fragment checks and dominance pruning can discard representations relevant under more complicated typing/size conditions; a fixed point is not a claim of global optimum. Size and work are explicit structural metrics; subset dominance on free symbols is not semantic necessary-information analysis. Actual minimum proof length/weighted proof cost, proof DAG sharing across solver sessions, global semantic state quotient, and learned scheduling/cost tuning remain future work.
- Shared action deliberately does not replace all structural proof-state equality; only its internal e-graph has class sharing. Default ordinary solver is unchanged unless explicitly configured. The extracted certificates remain independently checkable from their premises even if graph search fails to discover other equalities. Regression timing and handcrafted transfer controls do not establish generality or speed.
- Previous GitHub write denied. Standalone V122 checkpoint, no push; historical archives unchanged.

## Reproduce

From extracted root enter versions/V122. Python + NumPy:

```sh
python -m unittest discover -s tests -p 'test_*.py' -v
PYTHONPATH=. python tests/egraph_experiment.py > runs/v122_development/egraph_experiment.json
PYTHONPATH=. python tests/replay_egraph_experiment.py runs/v122_development/egraph_experiment.json
PYTHONPATH=. python tests/replay_equivalence_experiment.py runs/v122_development/v121_equivalence_experiment.json
PSOLVE_SYMBOLIC_LIBRARY="$PWD/runs/v122_development/v119_promoted_library.json" \
PSOLVE_LEMMA_LIBRARY="$PWD/runs/v122_development/v120_promoted_lemmas.json" \
PSOLVE_REWRITE_LIBRARY="$PWD/runs/v122_development/promoted_shared_rewrites.json" \
PSOLVE_SHARED_REPRESENTATIONS=1 PYTHONPATH=. python tests/small_regression.py
sha256sum -c runs/v122_development/FROZEN_SHA256.txt
```

The manifest freezes source, tests, and included evidence. Re-running experiments into included paths changes report hashes.

## Proposed next milestone

Move from *local equivalent representations* to proof-carrying canonical information in the entire symbolic search state. Represent fact classes and derived requirements as shared, scoped objects; integrate class-aware premise matching for mathematical lemmas without eagerly normalizing one chosen form; preserve proof explanations and type conditions; distinguish proof cost, evaluation cost and required information in extraction. Test on a fixed separate evaluation set prepared before enabling learned catalogs. This is the next bridge to applying all engine capabilities to the engine's own symbolic knowledge.
