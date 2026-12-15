# V117 · symbolic information obligations and proof-space search

Development checkpoint, 14 December 2026. Based on the V116 delivered checkpoint (itself based on main commit 7d1adfaa09524825b76bc6fddb1ed6c03bc7813f). Credit: Daniel's self-application/necessary-information direction; implementation and exposed experiments by ChatGPT. No held-out problem read or used; no full benchmark claim.

## What changed

The missing piece was not another set-solving heuristic. V116 turned supplied instantiations into replayable objects; V117 turns a *need for information* into an object and searches over proof steps to meet it.

- `psolve/obligations.py`: a portable integer-member upper-bound obligation, explicitly assuming the source body and membership of one fresh arbitrary element. A queue joins known universal statements with known membership facts by exact structural equality of their domains. Conjunction elimination and name elimination expose further statements; newly derived membership statements can unlock instantiation. The search stores premise indices and extracts the dependency graph needed for a particular conclusion. No existential witness is guessed. The rule checker accepts only truth-preserving elimination rules, not bare substitution.
- `psolve/reasoning.py`: added conjunction and display-name elimination as declared operations.
- `psolve/boundproof.py`: portable arithmetic witnesses for affine comparisons, constant dividends with affine divisors, and polynomial divisibility. Reconstruct exact rational coefficients from syntax; check the arithmetic condition independently of the old Bounder.limit generator. The polynomial rule checks the Fujiwara inequalities directly. This shares the trusted polynomial parser and substitution implementation, not a separate formal proof assistant.
- The candidate space becomes an ordinary finite minimum problem in the same term language: select the checked candidate minimizing (upper bound, proof-step count, index). This is a genuine but limited self-application: candidate **selection** uses the existing evaluator; the forward proof search is still handwritten.
- `termops.py`: request the bound from the obligation search first. Use its proved unary predicate to filter the finite domain; membership facts derived by its program that do not depend on the fresh element may be forced for a positive-size set. Retain V116's unary/pair filters and bound fallback. The original full condition still checks final witnesses. New enumeration cap of 1,000,000 range values abstains rather than returns false. Legacy instantiation enumeration capped at 4096 per search; it remains optional.
- `evaluate.py` and `run.py`: save structured obligation results and certificates in direct reports. At most 40 distinct results per evaluation, including exploratory outer parameter values, not just indispensable candidates.
- `necessity_audit`: run the same obligation under rule/fact ablations. A recovered certificate is constructive evidence the removed ingredient is unnecessary at the requested target in that grammar. Saturated failure means necessary **relative to that implemented grammar and target**, not mathematical necessity. Resource exhaustion is unknown. Audit is an explicit experiment, not yet an automatic step in every solve.
- `countermodel`: ask the ordinary finite term evaluator for a valid set refuting a proposed upper bound; retain/replay the concrete witness. Failure to find in a bounded region has no proof force beyond that region. This is a foothold for counterexample-guided procedure construction; no automatic synthesis loop yet.

## Development evidence

Environment: Python 3.12.16, NumPy installed, OR-Tools absent. Exact finite fallback used for the set controls.

| Check | V116 | V117 |
|---|---|---|
| Existing focused tests | 17 passed | 17 passed |
| New focused tests | n/a | 13 passed |
| Small unchanged regression (60 requests) | 48 done, 10 timeout, 2 error | 49 done, 9 timeout, 2 error |
| Jointly completed values | 48 | 48 / 48 agree |
| Original exposed M1-shaped control, 3s direct cap | done, 4, 0.124s | done, 4, 0.266s |
| Nested conjunction control, 3s direct cap | timeout, partial 4 | done, 4, 0.205s |
| Derived membership control, 3s direct cap | timeout, partial 4 | done, 4, 0.219s |

C11 cap 4 happened to finish in 1.975s in V117 vs timeout in the previous V116 run; this is close to the cap and is **not** attributed to the changes. No completed regression answer disagreed. Regression baseline is the saved prior V116 test, with unchanged encodings and the same nominal 2s cap; timing is not a controlled performance benchmark. Both errors are inherited direct real-domain enumeration errors.

New tests: 30 designed finite-oracle comparisons for the two new control families; generated polynomial witness checks, scope/nonempty handling, no projection from disjunction, missing domain membership, closure budget, tampering, exact environment, independent checker (old Bounder generator patched to fail), countermodel replay and rule/fact ablation. All 30 focused tests passed.

The direct comparison called SetReduction for n=1,2,3,4: V116 was unable to decide all four on each new control; V117 gave false,false,false,true on both. Each new fixture was designed to exercise this extension; they are not unseen evaluation problems. In the ordinary 25s scheduler run on derived_membership, direct evaluation finished in 0.209s and the report returned 4 with exhaustive-evidence label. Forty saved conditional bound certificates replayed; the direct comparison separately replayed 40 per control. These cover exploratory parameter cases, not 40 independent problem solutions or full optimum proofs.

## Necessity experiment

For n=4, a body containing `forall a in S: member(n,S)` and `forall b in S: forall c in S: c*c % b == 0` creates a need for a finite upper bound. The generated program uses the arbitrary member to expose `member(n,S)`, then produces `n*n % e == 0`. Exact arithmetic gives e <= 16. The checker uses both the linked-premise graph and the recorded coefficients.

Ablation for this body, target 16:
- Remove conjunction elimination: necessary in the grammar (saturated/open).
- Remove universal instantiation: necessary in the grammar (saturated/open).
- Remove display-name elimination: not necessary; replayable certificate retains the bound.
- Block the derived fact member(n,S): necessary in the grammar (saturated/open).

Countermodel to a proposed bound 3: S={4,8,16}, a valid cardinality-3 set with member 16. Search up to horizon 16 finds no countermodel to bound 16, which by itself proves nothing for larger elements. The arithmetic certificate is the proof of that upper bound.

## Deliberate limits / known issues

- Three logical rule forms (plus the admitted arithmetic laws) and the finite-upper-bound obligation type are supplied, not discovered. Forward chaining, its agenda and structural matching are handwritten. No explicit induction, arbitrary theorem rewriting, disjunction reasoning, existential witness generation, generalized symbolic necessary-information calculus, or automatic lemma/theorem discovery.
- One fresh arbitrary element in the new proof search. V116's two-element specialization and the existing CP-SAT/CEGAR algorithm are retained as a fallback/filter. Pattern matching is structural, not alpha-equivalence or semantic equivalence. No full type checker; mixed var/param names are refused for new proofs. The old route has inherited assumptions and limitations.
- Default 512 facts / 4096 rule attempts / 256 nodes per new derived fact; constructor also has a 0.25s deadline. Arithmetic expansion capped at degree 128 before squaring; inherited root and polynomial machinery remains trusted. A missing bound, unsupported fragment, exhausted budget, or absence of a tested countermodel never means no solution. Fallback old search may time out.
- Replay certifies the conditional upper bound and linked premises, not the entire final answer, CP-SAT infeasibility, every optional filter, or the outer optimum independently. Inherited heuristic assumptions elsewhere and the older narrow module are still to audit. Full 20-problem 60s benchmark, full M1 k=25, CP-SAT, Qwen and new held-out tests remain outstanding.
- Conservative arithmetic and search caps may change coverage for other inputs. The legacy path's arithmetic remains V116 Bounder.
- No new release tag or Git commit was made: the earlier V116 remote write was denied. No historical archive changes are included.

## What's next

V118: make the proof search itself a first-class problem, not only the selection of generated proofs. A grammar of typed actions and their preconditions should generate candidate programs; failed obligations (particularly missing membership and missing bound laws) should yield constraints on what actions can resolve them. Bring the historical cost, naming, symmetry/information-level, promotion and counterexample-guided machinery to procedures, starting with scoped proof-space experiments. Persist reusable parameterized programs only once their return obligations and dependency assumptions can be replayed for each invocation.

## Reproduce

From the repository root after extracting, enter versions/V117. With Python and NumPy installed:

```sh
python -m unittest discover -s tests -p 'test_*.py' -v
PYTHONPATH=. python tests/compare_controls.py
PYTHONPATH=. python tests/audit_obligation.py
PYTHONPATH=. python tests/trace_demo.py runs/v117_development/scheduler.json
PYTHONPATH=. python tests/small_regression.py
sha256sum -c runs/v117_development/FROZEN_SHA256.txt
```

To compare V116, use the same control script with PYTHONPATH pointing to the V116 engine. Run the old full harness with its environment configured; chain.sh contains inherited old paths and is not a portable V117 driver.
