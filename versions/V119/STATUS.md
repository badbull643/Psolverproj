# V119 · learned composite reasoning operations

15 December 2026. Development checkpoint based on delivered V118. Daniel's direction: apply the engine to itself and bring necessary information, naming, composition, invariance and cost to the symbolic representation. Implementation and exposed experiments by ChatGPT. No held-out problems read or used.

## What changed

V118 could construct a procedure in a supplied action grammar. V119 can mine useful fragments from verified programs, abstract their required input facts, generate an applicability contract, name and promote the resulting operation, and put the learned operation into a later synthesis grammar. The logic is conservative: a learned action never becomes a new axiom. It expands to already admitted primitive proof steps; the existing kernel replays the entire expanded certificate.

- `psolve/macros.py`: mine connected dependency slices with one return fact from primitive proof programs. Replace the boundary facts with abstract operand registers; retain necessary links and primitive operations. Each training occurrence expands and must give the original conclusion. No problem-specific template. Learn input arity, statement tags, direct structural domain equalities, residual legality checks for intermediate terms, and a return recipe (last primitive conclusion). A macro name is a deterministic content identifier. Its applicability is an ordinary `setof` term over the inferred type-restricted operand domains; the declared `macro_legal` residual predicate runs the exact primitive expansion. The residual checks dependent domains after substitution, not just tags.
- `Learner`: count each candidate at most once per distinct serialized proof context. Retain occurrence evidence (context hash, boundary fact indices and slice fact indices). Definition cost = primitive instruction count. For r distinct observed contexts and k primitive calls the abstract unit-call saving is r(k-1)-k. Require r>=2 and positive saving; use an ordinary finite maximum term to rank eligible definitions. Scores of overlapping macros are individual, not additive. This is a supplied description-cost model, not a measured general runtime guarantee.
- `LearningCatalog`: explicit shared learning state across independent `ProcedureSession` instances. Each new verified program can update the catalog and promote operations; subsequent sessions can use those operations without a manually prescribed macro. Export/reload via `MacroLibrary`. Default engine remains primitive-only unless configured or provided a catalog; no implicit hidden cross-worker promotion.
- `psolve/synthesis.py`: grammar can contain validated learned macros alongside declared primitives. Each macro is a single *search action* producing one concrete return fact from established inputs. Its intermediate facts are not available to other actions until independently derived, but are included in the certificate expansion. The final proof program contains primitive steps only, with links remapped and checked against the original context. Macro-only action grammars still rely on the declared primitive proof kernel for expansion. Removing a primitive by grammar ablation removes macros depending on it too.
- `psolve/obligations.py`: general `FactContext` for exact conditional fact goals under arbitrary explicitly supplied portable symbolic premises, no need for an integer-subset/upper-bound wrapper. These facts are not unconditional theorems. Upper-bound certificates still require the restrictive original context.
- `psolve/terms.py`: declared internal residual predicate `macro_legal` accessible through both interpreter and compiled terms; no opaque callback in the learned applicability expression. Full definitions and applicability query are portable and regenerated on load to reject inconsistent metadata.
- The ordinary set reducer uses a configured catalog when requested (env `PSOLVE_SYMBOLIC_LIBRARY` path to learned library JSON), tries the learned grammar first, retries primitive V118 search if needed, then retains labelled V117/V116 fallback. Each template is retained once in evidence, references its identifier on reuse, and revalidates every return for current inputs. A configuration is explicit rather than automatic runtime deployment of every definition.

## Development evidence

Python 3.12.16; NumPy installed; OR-Tools absent. All controls exposed, authored to test mechanisms. No full 20-problem 60s benchmark, CP-SAT, full M1 k=25, Qwen or truly unseen test.

- 53 focused tests passed (44 inherited, 9 new), including portable learned grammar, dependent-domain residual, static guard counterexample, malformed declarations, exact primitive expansion, arbitrary conditional fact contexts, macro-only search action grammar, catalog learning across solve sessions, input permutation and set-reduction integration.
- 60 unchanged small-case requests at the same nominal 2s cap with the promoted catalog explicitly loaded. Initial V119 run: 48 done, 10 timeout, 2 error, 48/48 jointly completed values agree with V118. Error cases inherited from direct real-domain enumeration. Timing is not a controlled benchmark. Final run after reporting changes: 48 done, 10 timeout, 2 error; 48/48 jointly completed agree. Detailed status/value differences (including nondecisive partials, if any) are in final_regression_summary.json.

### Learning experiment

The engine synthesized three general fact proofs with distinct arithmetic predicates and three bound proofs with distinct constant offsets. It mined ten distinct composite candidates from the six serialized proof contexts and selected four using the unit-call cost model.

| Learned definition | Primitive calls | Operand facts | Distinct contexts | Net unit-call saving |
|---|---:|---:|---:|---:|
| learned_28c1de9224c86fba | 5 | 2 | 3 | 7 |
| learned_da07806c0459395f | 4 | 3 | 3 | 5 |
| learned_6eb15461eca4a52c | 4 | 3 | 3 | 5 |
| learned_877de2da0b02e119 | 2 | 3 | 6 | 4 |

Selection is not a claim that the contexts are statistically independent. They are designed structural/arithmetic variants, not held-out solutions. The definition and uses overlap, so these gains cannot be summed as actual savings.

The two-step learned macro's input types are (UniversalStatement, MembershipStatement, MembershipStatement). Its code specializes the first universal with the second fact, then specializes the derived universal with the third fact. Static tags and the first domain match do not suffice: the second membership domain must match the result of the first substitution. The exact residual rejects both of two weak-static matches on the intentionally wrong dependent-domain control (static count 2, exact count 0).

On a new symbolic sequent with nested *dependent* domains and a different body, the promoted operation derives the target in one search action instead of two and expands to two primitive proof steps. All 24 permutations of this new sequent's assumption order succeeded at depth 1, with exact replay; no fixed original register indices are assumed. This is structural transfer on one deliberately constructed sequent, not a theorem of generalization.

On the exposed derived-membership bound control, the catalog learned on other constant-offset formulas permits a five-primitive-call procedure to be found as one search action. All five primitive steps remain in the checked certificate. This was also observed by the ordinary set solver with the catalog loaded.

| Experiment | Primitive-only search actions / states checked | Promoted search actions / states checked | Expanded primitive proof |
|---|---|---|---|
| dependent-domain fact goal | 2 / 3 | 1 / 2 | 2 steps |
| derived-membership bound | 5 / 15 | 1 / 2 | 5 steps |

Single-run synthesis timings for these two tiny examples: fact 0.00156s primitive vs 0.00225s promoted; bound 0.00451s primitive vs 0.00271s promoted. The abstraction may reduce search actions and increase matching/replay overhead. These are observations, not general performance proof.

### Ordinary solver results

| Exposed control, 3s direct cap | Primitive-only answer / search actions / seconds | Promoted answer / search actions / seconds |
|---|---|---|
| Original M1-shaped k=3 | 4 / 5 / 0.254 | 4 / 4 / 0.333 |
| Nested conjunction | 4 / 5 / 0.229 | 4 / 5 / 0.298 |
| Derived membership | 4 / 5 / 0.254 | 4 / 1 / 0.259 |

A whole bound evaluation includes exploring parameters and checking original witness conditions, not only synthesis. No wall-time speedup is claimed. Each configuration's three direct reports replayed 120 recorded certificates (one discovery + 39 reuses per control, including exploratory parameter values). Three synthesis queries independently reran and 117 transported certificates replayed for each configuration. Ordinary 25s scheduler on derived membership with learned catalog: answer 4, direct evaluation 0.270s; its evidence reports the learned operation; one discovery query reran and 39 transported certificates replayed from that separate report.

## Important scope / choices

- Learned operations are **compositions of existing verified primitives**, not new independently discovered mathematical axioms or arithmetic laws. Input constraints are inferred from code use, and the return contract is exact executable primitive expansion, not a symbolic theorem-schema with general metavariable/unification or a new proof calculus.
- The mining algorithm enumerates connected one-sink dependency slices of at most 5 primitive instructions (max 128 distinct candidates per proof); declared macro representation supports 2..8 primitive instructions with up to 4 external operands. Each rule name, source shape, primitive semantics, residual interpreter, cost model, and search strategy are still supplied. No automated invention of primitive actions. Macros cannot recursively call other macros; a learned program can be mined again after transparent expansion.
- Applicability uses a bounded typed tuple product (16,384 candidate combinations guard) and exact residual primitive checks. Failure at a resource guard is not an impossibility proof. Macro grammar limit 16, standard search depth/state/deadline caps carried forward. The fact-set state quotient is valid for the current uniform action cost and return semantics, not arbitrary history- or cost-sensitive systems.
- A learned action may be one search step but many kernel steps; shortest path in the expanded grammar is not necessarily fastest or the least primitive proof. Definition/use accounting omits dispatch, matching and verification costs. Library use opt-in, since measurements do not show uniform speed improvement. The process-local automatic catalog is explicit and has no cross-worker hidden mutation; persistence is a portable export and explicit reload.
- Fact-context goals establish only consequences under supplied premises. Bound proofs remain exact conditional certificates, not complete independent certificates of original optimization, CP-SAT infeasibility, or all solver routes. Other inherited heuristics and limitations remain.
- Previous remote GitHub write was denied. Standalone checkpoint under versions/V119; historical archives unchanged.

## Reproduce / use the learned catalog

From extracted repository root enter versions/V119. Python + NumPy:

```sh
python -m unittest discover -s tests -p 'test_*.py' -v
PYTHONPATH=. python tests/learning_experiment.py > runs/v119_development/learning_experiment.json
PSOLVE_SYMBOLIC_LIBRARY="$PWD/runs/v119_development/promoted_library.json" PYTHONPATH=. python tests/compare_controls.py
PYTHONPATH=. python tests/trace_synthesis.py runs/v119_development/promoted_controls.json
PYTHONPATH=. python tests/trace_synthesis.py runs/v119_development/scheduler.json
PSOLVE_SYMBOLIC_LIBRARY="$PWD/runs/v119_development/promoted_library.json" PYTHONPATH=. python tests/small_regression.py
sha256sum -c runs/v119_development/FROZEN_SHA256.txt
```

Use `PSOLVE_SYMBOLIC_LIBRARY` only with a catalog whose definitions can be validated. An absent variable selects the primitive-only grammar. Use `LearningCatalog` explicitly for multiple training sessions and export its active MacroLibrary. The old `chain.sh` is environment-specific and not a portable V119 driver.

## Next: V120

Construct more general symbolic lemma schemes: generalize repeated *conclusions* and premise structure (including scoped metavariables and dependency conditions), not only the execution graph; infer missing domain/side conditions using counterexamples, and ask the engine to prove the candidate rule by derivation from its trusted kernel before any promotion. Add a cost-aware selection of operations with actual matching/search/replay measurements rather than relying solely on unit-call compression. Extend the same information-level and necessity tests to those learned lemma schemes. Preserve explicit context and all failed obligations.
