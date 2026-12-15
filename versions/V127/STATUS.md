# V127 · Contract-directed abstract procedure definition synthesis

15 December 2026. Standalone checkpoint based on V126. Prior status:
runs/v127_development/V126_STATUS.md. The new search object is the
definition itself, not a concrete proof path followed by abstraction.

## Implementation

- `psolve/definitions.py`: portable input/output contracts over binder-free
  exact-ring comparison patterns, Boolean constants, named formulas, and
  conjunction. Numeric holes denote matched exact polynomial expressions,
  repeated holes enforce exact syntax, label holes designate matched
  display labels. Output holes must be bound by input patterns. Free fixed
  numeric symbols are rejected. The concrete context must explicitly
  declare all matched numeric atoms exact-rational; no numeric typing is
  inferred from syntax. This abstract subset does not yet cover the
  quantified/explicit membership sort-link constructors of V126, which
  remain available unchanged in the V126 library.
- Abstract interpreter checks unname, conjunction projection, certified
  algebra, equation, certified rewrite and explicit equality rewrite on
  symbolic registers. Numeric schema matching accepts polynomial terms
  containing abstract holes and reconstructs/checks the resulting
  coefficient certificate over holes. Rewriting must select a proper
  known numeric subtree; never guess a position inside a hole. Contracts
  are certified by symbolic inference, not by sampling a generic numeric
  evaluation. No new trusted mathematical rule: concrete application
  always uses ordinary V126 expansion and O.replay.
- Direct breadth-first search over abstract instruction definitions, exact
  ordered earlier-register references, and symbolic outputs. It enumerates
  logical projections and generates new algebra/equality/rewrite certificates
  from abstract input patterns and declared output/intermediate terms,
  optionally importing existing V126 typed numeric instruction schemas
  (without sort-evidence links). Imported schemas can introduce
  intermediate facts not explicitly requested. No concrete proof search,
  V126 source mining or concrete expansion is needed to construct a
  definition. Search starts from each of the declared same-arity case
  contracts; every generated pruned definition is separately checked
  on every contract. There is no semantic state quotient.
- Deliberately restricted grammar: paths add only new exact symbolic facts,
  terminate as soon as all outputs exist, and use existing bounded
  L.discover/E.discover certificate generators on explicitly requested
  results/intermediates or imported schemas. Direct new algebra/equality
  certificates use combinations of up to max_premises (default 2) distinct
  earlier comparison/equality registers; imported schemas retain their
  checked arities. Discovered rewrites are target-directed single-site
  replacements. This is not exhaustive of all straight-line programs,
  all certificates, all possible mathematical derivations, or definitions
  whose extra steps are needed only on other cases.
- `dom_procedure_definitions` ordinary finite domain rows contain canonical
  procedure core, instruction count, weighted work, used input slot count,
  number of covered cases, case indices, and used root indices.
  Ordinary minimum/maximum and existential witness queries select
  candidates by steps/work/information/coverage, with minimum coverage and
  optional available support subset. Work uses prior abstract positive
  weights, not runtime. Used support count refers to dependencies of
  returned proof, not total matched guard/interface slots. Candidate
  generation prunes unused instructions. `project` explicitly removes
  unused root slots and independently re-certifies the reduced contract.
- Certificate contains contract, definition, full abstract trace,
  used input roots and costs. `verify_certificate` recomputes all abstract
  steps and exact return patterns independently of search;
  `equivalent_on` certifies two definitions against the same exact contract
  outputs (not generic extensional equivalence). Algebraic substitution
  respects repeated holes and checked symbolic identities. Concrete
  polynomial caps, size limits, and residual certificate checking may still
  reject a matched binding; a contract is not a claim of total execution
  for arbitrary substituted terms. `invoke` matches the exact guard,
  checks declared sorts, expands and independently replays the concrete
  kernel proof. `verify_invocation` rejects altered proof/result/binding.
- Guarded portfolio search covers a finite set of explicit contracts.
  It keeps the cheapest representative of each identical coverage set,
  enumerates combinations by cardinality and selects with ordinary minimum
  (cardinality, summed abstract work, summed instructions), then a witness.
  Limits on case count, portfolio size and combination trials are explicit.
  `dispatch` chooses a matching certified body in work/step order, refuses
  overlapping matched contracts with different expected outputs, and
  distinguishes unmatched guard, ambiguous guard, concrete instance open,
  and budget exhaustion from proof failure. No unsupported case is
  silently treated as mathematical falsity.
- `GuardedDefinition` and portable `Library` integrate with
  `Grammar(definitions=(...))`, `PSOLVE_DEFINITION_LIBRARY` and the
  ordinary term synthesis/reducer session. Every offered action has a
  successful concrete guard and expansion. Selected output becomes a
  V126 procedure step containing only a primitive proof slice, including in
  scoped V125 optimization; other outputs are not made visible.
  Empty field omitted from serialized grammar; default behavior unchanged.
  The opt-in learned session allowance and primitive fallback also
  apply to this new family. Ablation of used primitive rules removes
  dependent definitions. A mismatch after abstract guard due to concrete
  checker limits may cause a conservative SearchIncomplete in grammar
  enumeration rather than a negative search answer.
- Defaults: max 5 instructions, 4096 abstract states, 30000 trials,
  1024 candidate definitions, max_premises 2 (up to 4 for direct discovery);
  8 contract cases, 16 explicit intermediate patterns, existing V126
  limits on input/output slots, code, binding count, polynomial size;
  32 guarded entries per library. Portfolio max 3 bodies and 20000
  combination trials by default. Report exhausted state/trial/definition/
  portfolio bounds separately. "Optimal within grammar" only means
  the finite productive first-return grammar and these certified bodies.
  Bounded depth is a stated search grammar, not a global theorem.

## Evidence and controls

- Seven pre-implementation frozen controls (evaluation_freeze.txt):
  mixed abstract contract, joint proof, two guarded cases, step/work/
  information tradeoff, rewrite, failed strictness guard, deliberately
  limited state budget. The targets are abstract contracts, not source
  proof observations. All search and library construction precede concrete
  transfer cases in experiment. Fixed cases are exposed development
  controls, not blind evaluations.
- Mixed contract: abstract named H0<=H1 plus H1<=H2 gives H0<=H2 in
  two instructions; ordinary grammar takes one guarded outer call on
  reordered, compound new inputs. No concrete mining involved; test
  disables Y.synthesize, V.from_program and Procedure.expand during search.
  Missing numeric declarations or mismatched middle reject binding.
- Joint abstract contract: 352 states / 795 trials, 2 definitions,
  minimum five instructions and one used input versus six independent
  instructions and two inputs. Selected joint primitive DAG transfers
  to fresh labels and named compound assumptions. A single output imports
  four sliced steps in the scoped solver without exposing the other.
- Tradeoff: one algebra instruction, work 4, support [0,1], versus
  two unnames, work 2, support [2]. Both have the same exact ordered
  return on the contract. Support restriction selects the two-step
  body. Projection re-certifies the one-input contract and transfers
  it without the unused premises.
- Direct/wrapped case family: one definition cannot cover both cases
  in this grammar; optimum single coverage is 1, two-body portfolio
  covers 2. In the frozen case bodies project existing matching roots
  (zero instructions). Additional nontrivial exposed portfolio uses
  two different one-step unnames, one per differently wrapped input,
  and transfers both; two-body total work 2, instructions 2.
  Overlapping guards with different returns are rejected in tests.
- A one-step certified rewrite discovered from H0+0<=H1 -> H0<=H1
  transfers to a compound expression. Work 2; both rewrite and
  algebra alternatives available in this grammar. Tests also check
  equation certification and explicit congruence.
- Existing V126 library's transitivity schema is imported as an
  abstract instruction schema. Three linked inequalities require a
  two-instruction definition when new direct certificates are limited
  to two premises. Without imported schema or requested intermediate,
  bounded grammar fails. Importing it constructs an unrequested
  abstract intermediate; alternatively specifying an intermediate
  also succeeds. The imported result transfers to a reordered
  four-premise context with distractor. This demonstrates new definition
  construction using prior symbolic procedures, not just replaying them.
- Unjustified strictness gives no definition within grammar, not a
  logical refutation. State limit 1 returns unresolved_budget.
- 150 automated tests (140 inherited, 10 new). Independent V127 export
  replay: 16 optimization queries, 26 abstract certificate occurrences,
  11 definition witnesses, 9 concrete DAGs, 4 ordinary synthesis
  queries, 4 scoped snapshots, 1 guard rejection, 4 bounded
  nonconstructions, 2 portfolio minima, 1 common-contract equivalence,
  1 projected contract and 1 explicit budget miss. V126 and V125
  evidence independently replay. Four positive ordinary synthesis
  queries use new guarded definitions in one outer call.
- All 12 fixed V124 cases retain 8 proofs and 4 bounded nonconstructions;
  identical outer action counts, kernel lengths and generated states
  when adding the nine V127 guarded entries to the V126 catalog.

## Numerical regression

Same V126 symbolic/macro/lemma/rewrite/proofopt and procedure
configuration plus nine V127 guarded entries: 60 nominal two-second
requests. V126 48 done / 10 timeout / 2 error; V127 49 / 9 / 2.
All 48 jointly completed values agree. C11 cap4 completes with value 4
(previously timeout partial 4); O07 cap4 still times out with partial
325554698241 (V126 partial 320615896065). No speed or generality claim;
timeouts depend on runtime. No correction of the two inherited errors
claimed. Library hash frozen before additional exposed evidence replay.

## Reproduce

From extracted V127:
```sh
PYTHONPATH=. python -m unittest discover -s tests -p 'test_*.py' -v
PYTHONPATH=.:tests python tests/definition_experiment.py
PYTHONPATH=. python tests/replay_definition_experiment.py runs/v127_development/definition_experiment.json
PYTHONPATH=. python tests/replay_procedure_experiment.py runs/v126_development/procedure_experiment.json
PYTHONPATH=. python tests/replay_proofopt_experiment.py runs/v125_development/proofopt_experiment.json
sha256sum -c runs/v127_development/evaluation_freeze.txt
sha256sum -c runs/v127_development/library_freeze.txt
sha256sum -c runs/v127_development/FROZEN_SHA256.txt
D="$PWD/runs/v125_development"
PSOLVE_SYMBOLIC_LIBRARY="$D/v119_promoted_library.json" \
PSOLVE_LEMMA_LIBRARY="$D/promoted_information_lemmas.json" \
PSOLVE_REWRITE_LIBRARY="$D/promoted_shared_rewrites.json" \
PSOLVE_PROOF_OPTIMIZATION=1 \
PSOLVE_PROCEDURE_LIBRARY="$PWD/runs/v126_development/procedure_library.json" \
PSOLVE_DEFINITION_LIBRARY="$PWD/runs/v127_development/definition_library.json" \
PYTHONPATH=. python tests/small_regression.py
```

## Next milestone

Infer and refine the contract itself: given families of obligations and
verified constructions, search for sufficient symbolic input patterns,
minimum required information, and provably valid guards; distinguish
generalizing a return from generalizing an applicability condition.
Integrate binder-safe quantified contracts and linked type evidence,
then let guarded abstract definitions generate subobligations. Measure
coverage on separately fixed unseen cases before claiming generalized
recursive self-improvement.
