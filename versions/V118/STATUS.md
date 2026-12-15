# V118 · procedure construction as a problem for the engine

15 December 2026 · development checkpoint based on delivered V117. Credit: Daniel's direction of applying the engine to itself and extending earlier capabilities to symbolic objects; implementation and exposed experiments by ChatGPT. No held-out problem read or used.

## Research change

V117 generated a fixed forward closure of symbolic facts and ranked the resulting proof programs. V118 poses an actual ordinary existential term over a dependent path domain:

    exists p in legal_programs(context, grammar, max_depth, max_states):
        proof_return(goal, environment, p)

The object sought is a legal program prefix, not a row representing a completed proof. The ordinary existential witness evaluator now serves both object-level existence problems and this self-posed construction problem.

### Implementation

- `psolve/synthesis.py`: portable typed action schemas (rule, input/output types, ordinary applicability query). The applicability queries are `setof` terms over pairs of operand indices and fact descriptors. The engine computes admissible action operands using its existing term evaluator. Conjunction and name elimination require the respective source shapes; universal instantiation requires a universal and an independently established matching membership fact. No arbitrary substitution is admitted as proof.
- `psolve/spaces.py`: generic `DependentPaths` space enumerates legal action prefixes lazily in breadth-first order. It is not proof-specific; it accepts any transition system and optional justified state equivalence. For this grammar the quotient is the set of structurally encoded facts: future legal actions and the return goal depend on that set, not on the order of its construction. Repeated facts cannot help this grammar. The search never calls V117 ProofSpace to generate candidates.
- `psolve/terms.py`: two internal declared operations, `dom_proof_programs` and `proof_return`, connect the synthesis domain and return checker to the term representation. No opaque callback appears in the generated term; grammar, context, exact numeric data and target are serialized. The rule definitions and obligation data are currently embedded as JSON string constants, and their declared semantics are implemented in Python. The existing interpreter and compiled evaluator both execute the query. A context identity check prevents a proof state from satisfying a goal posed under different premises.
- `psolve/evaluate.py`: extracted `scan_exists` as the common witness kernel. `witness_term` compiles an ordinary existential term and invokes this same kernel, without clearing outer evidence or spawning a nested process.
- Goal types: existing conditional integer-member upper bound (optionally requested at or below a specified value), and exact structural fact under the same upper-bound context. Full path is independently replayed, the relevant dependency program extracted, and arithmetic witnesses verified using V117's checker. Candidate success is a proof of the stated conditional return obligation.
- `termops.py`: the actual set-reduction route requests V118 synthesis first; V117 forward proof space is built lazily as a labelled fallback. V116 optional filters and bound fallback remain. A program is retained within one obligation and replayed for each new parameter environment. If any step or return obligation fails it is not reused. The old body still checks witnesses.
- `ProgramTemplate`: portable action-index program; tries transfer to another compatible context by replaying from the new assumptions and rechecking the new return goal. No bound or theorem is carried over unchecked. Program retention is supplied; no cross-problem automatic promotion/cost threshold or persistent program-learning registry yet.
- `requirements`: inspect the successful program's own non-root membership premises and automatically pose a separate fact-synthesis query for each. The engine can construct a proof of an information requirement of its own procedure.
- `diagnose` and `refine_bound`: ask for a concrete countermodel to a provisional bound using the existing finite evaluator. Strengthen the requested return condition and search again if needed. A matching arithmetic upper-bound certificate and a checked feasible set attaining its limit form a `TightBound` certificate. Bounded negative probes alone never establish truth. If synthesis or tightness search fails, retain the strongest verified result and mark the rest open.

## Evidence

Python 3.12.16, NumPy present, OR-Tools unavailable. No hidden benchmarks or full M1 k=25; all controls exposed and designed to exercise specific mechanisms.

- 44 focused tests passed (30 inherited, 14 new). In particular V118 is tested with V117 ProofSpace patched to raise, including the actual SetReduction route. Portable query round-trip, interpreter and compiled evaluator agreement, context separation, action-domain typing, tampering, bounded failure, path quotient, fact subgoal, rule ablation, reuse/transport, and bound refinement/tightness all tested. Inherited 30 finite-oracle comparisons still pass.
- Unchanged small regression (same 60 requests, nominal 2-second caps; V117 saved prior run): 48/48 jointly completed agree. V117 49 done, 9 timeout, 2 error; V118 48 done, 10 timeout, 2 error. C11 cap 4 changed from done at 1.975s to timeout with the same partial value 4. O07 partial timeout changed; neither partial is decisive. The two errors are inherited real-domain enumeration errors. Not a controlled performance benchmark; no completed answer disagreement.

| Exposed control (3s direct cap) | V117 direct | V118 direct |
|---|---:|---:|
| original M1-shaped k=3 | 4 / 0.266s | 4 / 0.270s |
| nested conjunction | 4 / 0.205s | 4 / 0.230s |
| derived membership | 4 / 0.219s | 4 / 0.216s |

Each final V118 direct report contains one newly synthesized program and 39 parameterized reuses (40 cap on distinct retained obligation records; the outer evaluator explores many parameters). All 120 recorded bound certificates replayed. A separate replay of the reports reran all 3 synthesis queries and verified all 117 transported certificates. These are evidence records, not 120 independent problem solutions. The ordinary 25s scheduler run on derived membership returned 4 with direct evaluation 0.264s and exhaustive-evidence label; one synthesis query reran and 39 transported certificates replayed from that separate report.

### Proof-space construction experiment

For the derived-membership control at n=4, the returned program has five actions:
1. Project the first conjunct.
2. Project the second conjunct.
3. Instantiate the first universal with e to derive member(n,S).
4. Instantiate the second universal with e.
5. Instantiate its remaining universal with the newly established member n.

The resulting statement is n*n % e == 0, yielding e<=16 by the exact arithmetic witness. The search checked 15 quotient states, generated 22 states, processed 29 legal nonredundant transitions (8 merged states), and reached depth 5. Depths 0,1,2,3,4 returned no program in the declared depth-bounded grammar (1,3,6,9,12 checked states respectively), and depth 5 succeeded. Thus this is a shortest action sequence *within the admitted grammar and unit-action model*, not a theorem about all possible proofs or cost in time. Automatic analysis extracted member(n,S) and the same engine synthesized its two-step prerequisite proof. Refuting target 3 at n=4 produced feasible S={4,8,16}.

### Return-goal refinement experiment

Given a set of two positive integers and a body with a shallow universal bound 20 and a deeper named bound 7, unconstrained synthesis first yields 20. It finds no countermodel to 19 in the searched region; that observation is not used as proof. A stronger construction query requiring L<=19 then returns the distinct verified bound 7. A replayed feasible set {1,7} attains 7 and refutes 6, proving that 7 is genuinely the least integer upper bound for that exact context, not merely the best found by the grammar. This is an exposed control, not a general theorem discovery claim.

### Structural transfer experiment

The synthesized action path for derived membership was replayed for 24 permutations of the set/binder names, each at 3 numeric parameter values: all 72 checked return certificates verified. This is a sample of name invariance and parameter transfer, not a general completeness/equivariance theorem and not a test over 72 unrelated problem statements. Illustrative one-run timings: 72 template replays total 0.051s, 24 fresh syntheses total 0.105s, excluding independent verification after each timer. Not a controlled general speed benchmark.

## Important limits and decisions

- The grammar registry, exact operation semantics, fact descriptors, transition and state-equivalence logic, bound theorem rules, two goal types and constructive search order are supplied. Applicability is a term query, the construction is an ordinary existential witness problem and the prerequisite goals can be generated from its own program; the engine has not yet discovered new primitive rules or generated new grammar definitions.
- It uses a **specialized internal program domain and return predicate**. Breadth-first traversal is generic but implemented in Python. This is not a complete self-hosting of all proof machinery, nor a proof assistant independent of the shared trusted base.
- Default max depth 8, max states 4096 and max edges 16*states; max nodes 256 for each derived term; optional deadline .25s and at most 4 new synthesis environments per set-reduction session before fallback. A term-size guard can stop an entire search conservatively. A depth miss says no program within that grammar/depth if the space was exhausted; budget exhaustion is unknown. No miss establishes mathematical impossibility. State quotient depends on fact-set-only goals and semantics, not arbitrary future cost/history-sensitive rule systems.
- The shortest successful prefix is first; this need not yield the tightest arithmetic bound, whereas V117 selects the smallest bound among its forward closure. Explicit refine_bound can seek stronger goals and prove tightness with a witness, but is currently an experiment, not invoked by every set reduction. Time and coverage may regress. All inherited optional filters/fallbacks, heuristic stop rules, CP-SAT assumptions and unbounded routes remain subject to their previous limitations.
- Program transfer applies action indices to a compatible new proof state and independently checks the result. Not arbitrary analogical reasoning, semantic equivalence, universal generalized laws, proof completeness, or learned strategy promotion. Scope uses V117 UpperBoundObligation context; fact goals are under those assumptions, not general arbitrary sequents.
- No complete independent certificate for final outer optimum or all CP-SAT decisions. OR-Tools, full 20-problem 60s benchmark, full M1 size, Qwen, and genuinely unseen problems are not yet tested.
- The prior remote GitHub write was denied. This checkpoint is supplied independently under versions/V118; no historical archive file modified.

## Reproduce

From extracted repository root, enter versions/V118. With Python and NumPy:

```sh
python -m unittest discover -s tests -p 'test_*.py' -v
PYTHONPATH=. python tests/compare_controls.py
PYTHONPATH=. python tests/synthesis_experiment.py
PYTHONPATH=. python tests/trace_synthesis.py runs/v118_development/v118_controls.json
PYTHONPATH=. python tests/trace_synthesis.py runs/v118_development/scheduler.json
PYTHONPATH=. python tests/small_regression.py
sha256sum -c runs/v118_development/FROZEN_SHA256.txt
```

The inherited chain.sh has old environment-specific paths and is not the V118 driver.

## Next research question

V119: make the grammar itself an object of construction and generalize the return-obligation interface beyond the upper-bound context. Treat a blocked action or unproved return condition as a constraint on a proposed rule or reusable lemma, test necessary information/structural invariance under transformations, synthesize the rule/program from existing typed primitives, and verify on scoped exact cases. Develop promotion and cost measures for proof procedures rather than supplying a new menu of constructions. Retain an explicit trustworthy kernel and distinguish learned candidate rules from proven logical rules.
