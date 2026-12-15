# V128 · Contract discovery, guarded repair and scoped generalization

15 December 2026. Standalone checkpoint derived from V127 (prior status:
runs/v128_development/V127_STATUS.md).

## What changed

The engine can now search for the contract as well as the definition which
implements it. An obligation family supplies full contexts and target tuples,
not hand-selected premise patterns. This is a new metalevel construction
domain, not an additional trusted mathematical inference.

- **Joint generalization.** psolve/contracts.py aligns subsets of premises by
  statement root across up to four examples, including reordered facts;
  structurally anti-unifies them and their outputs. Repeated vectors of
  concrete expressions become shared holes, common arithmetic structure and
  constants are preserved, and labels/domains have separate hole namespaces.
  Every candidate contract goes through V127 abstract definition search,
  projection of unused roots, abstract certification and concrete replay
  on each example. The witness stores the alignment, projected roots,
  cost, conditional premises (if any), and concrete executions.
- **Information selection.** A new ordinary finite term domain,
  dom_inferred_contracts, allows minimum and witness queries over missing
  hypotheses, information (used input slots), steps and weighted work.
  Each objective is independently selectable; a bound on missing guards
  is enforced. Exhaustion and partial search are distinguished.
- **Guard repair.** Exact polynomial residual division can propose a sign
  guard for multiplication, and weak premises can be strengthened to strict
  comparisons. These are candidate *sufficient* hypotheses, not claims of
  necessity. A conditional witness explicitly appends a missing hypothesis
  to that example's context. It never records the conditional result as a
  consequence of the original assumptions. Concrete exported definitions
  require all input guards. C.requirements matches known slots and the
  requested result to generate fully bound comparison subgoals;
  C.discharge uses existing exact algebra/equality certificates to prove a
  requirement and then replays the entire composed proof under the original
  context. Unproved guards remain unresolved.
- **Scoped definitions.** V127 contracts now admit one universal binder,
  explicit membership, domain holes, and local bound_ref(0) occurrences.
  Alpha-renamed concrete binders match by identity of bound positions,
  not by textual name. Matching rejects capture or mismatched membership
  domains. The new abstract instantiate_one instruction links the universal
  and membership slots. Direct integer membership of an atomic numeric
  hole can establish that hole's sort, with explicit linked proof evidence
  on subsequent numeric instructions; other holes still require context
  numeric declarations. No new trusted primitive rule; V126 procedure
  expansion and O.replay remain the concrete proof authority. Legacy
  binder-free contract encoding remains unchanged.
- **Promotion.** Seven selected certified definitions are exported to
  contract_library.json (including conditional guarded schemas).
  combined_definition_library.json adds the V127 definitions. Existing
  synthesis accepts them through its guarded definition action, and the
  ordinary set reducer loads them through PSOLVE_DEFINITION_LIBRARY.

## Frozen exposed evaluation

Fixture tests/fixtures/v128_contract_discovery.json was hashed before
implementation. All fitting/selection/export precedes creation of the
concrete transfer controls in tests/contract_experiment.py.

| Case | Result |
|---|---|
| Minimum support vs shortest | One input, two unname steps vs two inputs, one step |
| Reordered family + distractors | Two discovered inputs, one step; compound transfer |
| Sign guard | 0 <= multiplier; conditional only; discharged from 1 <= multiplier |
| Strictness repair | One strict premise needed by selected proof; weak-only rejected |
| Quantified contract | Two inputs, two steps; new binder, labels, domain |
| Linked sort | Two inputs, two steps, work 4; noninteger domain rejected |
| Budget control | unresolved_budget, no claim of impossibility |
| Additional upper-bound family | Two inputs, three steps; bound 13 transferred into ordinary set reduction |

157 unit tests (150 inherited + 7 new), all pass. Independent replay of
11 ordinary contract minimum queries, eight selected records, 19 concrete
kernel DAGs (including four additional transfers and the composed guard
discharge), four ordinary synthesis queries and two set-reducer certificates.
Two unconditional no-contract results in the restricted grammar and one
budget exhaustion are explicitly recorded. Inherited V125, V126, V127
experimental exports independently replayed.

## Boundaries and open gaps

This is a finite exposed evaluation, not a statistical held-out benchmark.
Defaults: four selected inputs per family member, 4096 alignments, 512
distinct candidate contracts, 512 records, abstract depth three with
bounded state/certificate search. Completeness is only relative to this
enumerated grammar; type and polynomial caps can reject concrete bindings.
Input/output structure is syntactic, not semantic anti-unification.
One universal binder (no nested quantification or quantified returns);
domains limited to named set variables/parameters and literal integer
ranges. Linked integer typing applies to direct atomic membership input.
Only one repair guard at a time, with explicitly limited sign/strictness
proposals. Requirement discharge is an explicit API using direct bounded
algebra/equality search, not global recursive backward scheduling.
No learned ranking or automatic induction of arbitrary mathematical rules.

## Next step: V129

Integrate guard/subobligation planning into the engine's normal synthesis
and proof-information scheduler: backward matching from goals to guarded
definitions; memoized, cycle-safe bounded subobligation construction;
selection by joint proof cost and information, with independent replay.
Permit reuse of previous procedures and inferred definitions within the
planner. Preserve guarded failure semantics and test ablations against
forward-only synthesis before broadening quantifier nesting.

## Reproduction

From this checkpoint root, with Python 3:

    PYTHONPATH=. python -m unittest discover -s tests
    PYTHONPATH=. python tests/contract_experiment.py > runs/v128_development/contract_experiment.json
    PYTHONPATH=. python tests/replay_contract_experiment.py runs/v128_development/contract_experiment.json
    sha256sum -c runs/v128_development/FROZEN_SHA256.txt

The archive contains prior checkpoint controls, libraries, proof traces,
and all source. Regression summaries and frozen hashes are in
runs/v128_development/.
