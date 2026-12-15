# V120 · learned mathematical lemma schemes

15 December 2026. Development checkpoint based on delivered V119. Direction: apply the engine to itself, carrying its existing proof construction, abstraction, naming, applicability, necessary-information/counterexample analysis and reusable symbolic operations into mathematical statements. Implementation and exposed experiments by ChatGPT. No held-out problems read or used.

## What changed

V119 learned a *procedure* (an instruction sequence whose boundary inputs are facts). V120 learns a *conditional mathematical statement*: a pattern of assumptions and a conclusion, jointly generalized from checked proofs, with a proof of its universally quantified scope. The statement is not merely the original sequence with new register names.

- **`psolve/lemmas.py`** introduces exact rational polynomial comparison schemes. From 2 distinct verified observations, anti-unify their entire sequent: preserve common operators and literals, replace differing numeric subterms with typed metavariables, and share a hole when its vector of source subterms repeats. Symbolic atoms are abstracted even when names agree. Align compatible premise permutations (up to 4!); a reordering of the same sequent is not a new observation. Construct a candidate hypothesis/conclusion pattern, try to prove it, and retain source and failed-alignment evidence.
- **Certificate calculus.** For each comparison define its polynomial residual as RHS minus LHS. Prove the target residual is an exact polynomial identity equal to a nonnegative rational slack plus a weighted sum of the premise residuals. Every multiplier is either a nonnegative literal polynomial or a positive rational multiple of the residual of an explicitly established comparison premise. Strict targets also require strictly positive slack or a strictly positive multiplier on a strict premise. Generator uses sparse exact Fraction arithmetic, constant cone combinations via exact elimination, one polynomial quotient, or a common-sign-factor lift of a multi-premise cone. The checker independently verifies identity/sign/strictness; it does not call the generator or the learner. Proof is over universally quantified rational-valued holes, not finitely many sampled values.
- **Side-condition repair.** If a one-premise generalization fails, ask the ordinary existential term engine for a bounded counterexample. Exact polynomial division of the target residual by the original premise residual can expose a multiplier with unknown sign. Derive a nonnegative or strictly positive guard as appropriate; verify the repaired theorem and verify that both original examples support the guard (not just that a sample happens to fit). No promotion from an unrefuted conjecture alone.
- **Names, applicability and execution.** Each certified scheme has a content-addressed name, numeric sort, explicit hypotheses, conclusion and certificate. It generates an ordinary `setof` over type-tagged fact index tuples, with `lemma_legal` checking structural matching, repeated metavariables, declared numeric sorts and concrete certificates. It is portable and validates its own generated contract when loaded. A lemma is a search action alongside earlier logical rules and V119 macros. Its proof step records the actual conclusion and the instantiated polynomial certificate with explicit earlier premise references. Replay can check that proof without the learned catalog or synthesis algorithm.
- **Explicit mathematical types.** A generic `FactContext` may declare the free var/param symbols that range over exact rationals; undeclared symbols cannot be used by arithmetic replay or learned applicability. The existing integer-set upper-bound context entails the type of its arbitrary member directly. It does not silently infer that all parameters or other symbols are numeric. The schemas and proof context record these sorts; this avoids interpreting arbitrary symbolic objects as numbers.
- **Self-application.** An explicit `LearningCatalog` can observe successfully replayed proof programs and promote certified schemes across separate solve calls. It retains active definitions (up to 16), using them on the next fact synthesis. The second learning round in this checkpoint takes actual programs constructed with the first learned lemmas as evidence and certifies a stronger combined mathematical statement. No circular proof: concrete certificates use only previously established facts and exact identities.
- **Necessity and existing solver integration.** `audit_premises` removes each hypothesis in turn, attempts a new exact proof and otherwise asks the ordinary bounded witness engine for a counterexample. A concrete counterexample establishes that a hypothesis is necessary relative to the other hypotheses, over the rational sort; failure to find one is unresolved. The existing synthesis requirement extractor re-poses derived arithmetic premises (in addition to membership premises) as fact goals. The optional `PSOLVE_LEMMA_LIBRARY` configuration loads a portable certified catalog alongside `PSOLVE_SYMBOLIC_LIBRARY`. The existing set reducer can use the new type-safe arithmetic consequence to discharge a V117 affine bound obligation, with V118/V119 fallback and original-condition witness checking retained.

## Exposed development evidence

Python 3.12, NumPy installed, OR-Tools absent. 70 focused tests passed (53 inherited + 17 new). Controls authored for these mechanisms, not held-out benchmark cases.

### Learned statements

Four first-round observation proofs cover two structural families (scaling and transitivity), two additional observations strict scaling. Expressions differ in structure, not just variable names. The first scaling example uses literal 2, second uses 3; the inputs also vary between atoms and compound polynomials. The learner independently produced the following exact schemes with rational metavariables:

| Round | Hypotheses | Conclusion | Certificate |
|---|---|---|---|
| 1 | a <= b; 0 <= k | k*a <= k*b | k(b-a) |
| 1 | a <= b; b <= c | a <= c | (b-a)+(c-b) |
| 2 | a <= b; b <= c; 0 <= k | k*a <= k*c | k(b-a)+k(c-b) |
| Strict family | a < b; 0 < k | k*a < k*b | k(b-a), strictly positive |

The scaling scheme initially lacked its multiplier-sign hypothesis. The ordinary existential evaluator found a=-2, b=-1, k=-2, which satisfies a<=b but violates k*a<=k*b (4<=2 is false). Exact polynomial division independently produced multiplier k and the repaired sign guard 0<=k. For strict scaling, a strict multiplier guard was required; a weak guard is insufficient (k=0). All nine individual hypothesis-removal audits across the four promoted schemes returned concrete counterexamples. Two additional counterexamples came from the initial unrestricted scale schemes. Unsupported unrelated generalizations remain unpromoted.

Second-round training consists of two *engine-generated programs* using the first two learned lemmas, one over fresh variables and another over compound polynomials. The generalization is checked as a new identity over three hypotheses. The later catalog does not need the first two lemmas to replay this one-step arithmetic certificate. On a fresh rational-offset/nonlinear-expression control:

| Grammar | Depth limit | Result | Checked states | Search actions | Kernel steps |
|---|---:|---|---:|---:|---:|
| V119-style logical primitives | 3 | no program in grammar | 1 | — | — |
| First-round lemmas | 1 | no program in grammar | 5 | — | — |
| First-round lemmas | 2 | proved | 15 | 2 | 2 |
| Second-round lemma alone | 1 | proved | 2 | 1 | 1 |

All 6 permutations of that control's three hypotheses proved the target in one search action and one algebra certificate step. Separate unit tests cover 12 permutations of two additional compound rational transfer controls, evidence alignment with reversed premise order, duplicated evidence, absent and wrong-sign guards, strictness, sort violations, tampering and independent proof replay. Single-run timings for the two successful second-round configurations are about 0.018s and 0.005s respectively, not a general speed claim.

The previous V119 learned two-instantiation macro supplies a required arithmetic comparison in a new quantified sequent. With logical primitives and the first-round lemmas it takes three search actions and three kernel steps; with the learned macro and lemma together it takes two search actions and three kernel steps. At depth two, logical primitives plus lemmas alone fail to find a program. Mixed proofs retain both logical and arithmetic links, and macro mining still extracts the logical slice without misclassifying an arithmetic step as a primitive macro instruction.

### Existing integer-set solver bridge

Control: for every member x of an integer subset of positive integers, x<=x*x and x*x<=7. The old proof grammar reaches both nonlinear inequalities but cannot derive an affine bound certificate. The learned transitivity lemma gives x<=7. The existing V117 independent arithmetic-witness checker certifies bound 7, with four linked logical steps and one algebra step. The requirement extractor reconstructs proofs of both arithmetic premises. This is a deliberately loose bound (valid members are 1 and 2), not the tightest possible mathematical bound.

The ordinary `SetReduction` with exported catalog loaded obtains the new certificate and checks the original conditions. Size 2: true, finite oracle witness {1,2}; size 3: false, no size-3 witness in 1..7. Both decisions used a recorded lemma action, and certificate replay checked the exact bound under the original integer-subset obligation. Legacy fallbacks are not disabled, so this demonstrates a new certificate route, not a claim that the earlier entire solver could not answer the control.

### Replay and regression

The independent evidence replay loads the catalog from JSON, verifies all 4 lemma schemes, replays 32 serialized proof-program occurrences, reruns 22 transported synthesis queries using both evaluators and the witness evaluator, checks 4 recorded bound-certificate occurrences, and rechecks 11 counterexample queries/witnesses. Counts include repeated proof occurrences in certificate and synthesis evidence. The generator and `Lemma.instantiate` are explicitly disabled in a unit test while an already transported algebra proof is replayed.

60 unchanged exposed small-case requests at nominal 2s cap. Baseline copied from V119 final report; V120 ran first with the V119 macro catalog only and then with the V119 macro catalog and new V120 lemma catalog both enabled. Each final respective run had 48 done, 10 timeout, 2 error; 48/48 jointly completed values agree. The errors are inherited direct real-domain enumeration failures. Nondecisive timeout partial-value changes are recorded in `regression_summary.json`. The first macro-only regression preceded the final integer-sort bridge; the both-libraries run exercised the current implementation. No general timing or benchmark improvement claimed.

## Scope and known limitations

- Supplied calculus, anti-unification, candidate grammar/search strategy, sign proof rule and exact ordered-ring normalizer. The engine discovered and certified *schemes within that calculus*, not the calculus itself. The independent verifier is a small new trusted rule in addition to V119's logical rules and V117's bound arithmetic. It shares the declared term codec and exact arithmetic. Not an arbitrary theorem prover, induction, set-theoretic equality, division, powers, modulo, or general first-order unification. Supported syntax is exact integer/Fraction literals, rational variables/parameters (or typed holes), +, -, unary minus, *, and <=/< comparisons.
- Proof generation: at most 4 premise comparisons, 8 holes, 256 term nodes, polynomial degree <=8, <=128 monomials, up to 128 compatible example pairs per learning pass and up to 24 distinct premise alignments per pair, capped polynomial division, max 16 active lemmas, and 16,384 operand tuple guard. The finite counterexample grid defaults to [-2,2] and at most 20,000 assignments. These are resource/fragment limits, not mathematical impossibility results. Only sign guards inferred by one-premise exact quotient repair; more complicated conditions are not inferred. No arbitrary cost-optimal scheme selection yet, nor alpha-equivalence deduplication of all observation expressions or lemma premise orders.
- Applicability is exact structural matching (with repeated holes), not AC-normalized matching, semantic unification or guard proving at call time. A guard must be an established fact with matching syntax, or obtained through other legal proof actions; even a true numeric condition is not silently added. Case-based examples are verified conditional proof programs; no claim that assumptions supplied by a caller are unconditional facts.
- First successful certified alignment is chosen; a bounded pass does not enumerate all possible useful generalizations. Observation evidence comes from explicit proof contexts and is not statistically independent. New second-round lemma improves proof length/state count in the exposed example, not necessarily total cost (definition/matching/checking costs matter). The explicit catalog is session-local, with export/reload, not hidden global learning or automatic promotion across unrelated workers.
- Only the already typed arbitrary member is admitted for algebra in the standard integer-set obligation; unrelated numeric parameters, equality, richer arithmetic and binder/domain type inference are future work. Generic rational context supports explicit parameter declarations. Existing bound proof and fallback limitations remain. No full 20-problem 60s benchmark, CP-SAT, full M1 k=25, Qwen or genuinely held-out evaluation.
- Previous remote GitHub write was denied. This is a standalone checkpoint under versions/V120, no commit pushed. Historical archives unchanged.

## Reproduce / use

From extracted repository root enter versions/V120. Python + NumPy:

```sh
python -m unittest discover -s tests -p 'test_*.py' -v
PYTHONPATH=. python tests/lemma_experiment.py > runs/v120_development/lemma_experiment.json
PYTHONPATH=. python tests/replay_lemma_experiment.py runs/v120_development/lemma_experiment.json
PSOLVE_SYMBOLIC_LIBRARY="$PWD/runs/v120_development/v119_promoted_library.json" \
PSOLVE_LEMMA_LIBRARY="$PWD/runs/v120_development/promoted_lemmas.json" \
PYTHONPATH=. python tests/small_regression.py
sha256sum -c runs/v120_development/FROZEN_SHA256.txt
```

The SHA256 manifest covers frozen source, tests and included development reports, not transient caches. Re-running experiments or tests into included report paths changes those hashes.

## Proposed next milestone

Unify the existing symbolic rule families with a more general typed lemma grammar. Add proof-producing equality/congruence/rewrite rules and safe domain-derived numeric typing (including parameters when established by explicit domain facts), then use the same necessity and cost mechanisms to choose reusable learned lemmas on independent problem families. The larger objective is a single symbolic information/operation/proof representation on which the same engine can operate, rather than a constantly growing collection of hand-written proof-family exceptions.
