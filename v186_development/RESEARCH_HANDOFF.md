# Toward original G1 after V186
V186 is an exact executable finite-program architecture, with actual
cross-task program transfer and exact dynamic representation repair.
Neither broad coverage nor net efficiency improved; a wholly new finite
VM is not a complete general engine. Do not treat the result as a
reason to reintroduce a manually selected portfolio as the end goal.

The main blocker is not lack of more hand-written technique families.
It is that **the proposed representation itself can be too expensive to
construct**. In 34/61 failures the compiler exhausted work; 13 more
failed during elimination. An eager finite relation graph is too narrow
a representation universe, just as the former fixed solver families were.
A 4x budget rescued 11/47 paid-cap failures; 36 still failed.
The current learned relative-address macro grammar executes but is
frequently only partially applicable (688 partial calls), leading to a
small net overhead and no new coverage. Improve the *construction
language*, not just ranking.

Next architecture: represent lazy scoped relations, symbolic
continuations, rewrite/equivalence witnesses, circuit representations,
proof obligations, reusable program fragments, and mathematical
operations as first-class typed data. Allow a program to change not
just elimination order but representation **before materialization**.
A candidate transformation must preserve an explicit denotation
(equality of relation/function/continuation, or checked implication),
and checker needs proof/coverage rather than sample equality.
When a representation exceeds legitimate resource costs, keep its
unresolved obligation and construct an alternative representation,
not repeat direct enumeration. Reify the earlier verified mathematical
methods as executable definitions with semantic contracts, not native
hardwired branches; the engine must be allowed to invent/combine their
structure. Integrate scalar design/cut construction with the same
program language so solving programs and representations themselves
are constructible goals. Discover guard/generalization contracts and
retain counterexamples, evaluate reusable methods by actual
cross-task payoff inclusive of discovery/replay. A symbolic/unbounded
proof path requires universally sound axioms/semantic check, not
finite-grid extrapolation. Keep minimal immutable semantics/checker.
No artificial structural caps; real paid/time/memory budgets are
necessary. Evaluate independently authored tasks when possible.
No Qwen/G2 unless requested.

## Reproduction
The full experiment archive was locally verified but is not published on this branch. Use the browsable source and literal inputs; decompress catalogue.json.gz to catalogue.json. PYTHONPATH=. PYTHONHASHSEED=0
PYTHONDONTWRITEBYTECODE=1 for solver. Check engine_frozen.sha256,
inputs_frozen.sha256, harness_frozen.sha256, learning_frozen.sha256.
Run python -m unittest discover -s tests. From clean copy remove
training/results/budget_diagnostic and stored catalogue if retraining.
Run audit/train.py; audit/check_training.py, then audit/run.py.
Use stored cases/references.json (fresh reference script uses previous
development directory only to recover historical refs). PYTHONPATH=.:audit
python audit/score.py. For post-primary diagnostic run
audit/budget_diagnostic.py and audit/score_budget.py. No answers read
during training or primary. Hardware/time changes may alter cutoffs.
