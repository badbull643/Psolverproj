# V185 → original G1 completion direction

Daniel's instruction: pursue the original general problem-solving engine,
not the separate Qwen goal, and stop incremental technique optimisation.
V185 is the integrated prototype, not completion. Read STATUS.md,
THEORY.md, HARDCODED.md, V185_PROTOCOL.md and TRAINING_REFREEZE.md.

**Evidence:** the generic residual construction independently solves 39
general tasks via literal representations, achieves 76 checked outcomes
across 96 with inherited evidence, but loses two answers to the existing
general control and gains none. It is a useful semantic mechanism but
the portfolio does not create a stronger general engine by itself.
The new generic construction can solve 9/12 typed output contracts,
yet learned objects did not contribute to any successful evaluation.
A collection of routes plus a payoff allocator is not the original
minimal-core end goal.

**Next major step, not another scheduling tweak:** reify solving programs,
representation changes, residual transitions, failure witnesses,
object definitions and objectives as executable typed objects in one
construction language. A generic attempt must produce either a result
or an explicitly scoped unresolved obligation. Use the exact residual
identity invariant as a common proof boundary. For a proved insufficient
interface, synthesize a new distinguishing operation or transformation;
for a too-expensive residual expansion, synthesize a representation or
continuation program and verify its equivalence/coverage to the original
query. Retain all admissible constructions, use empirical payoff to
choose work (not structural vetoes), and reuse named verified definitions
inside general evaluation rather than only cut/design searches. A new
program must advance the original question; failed/counterexample
obligations remain available and no failure is a global impossibility
claim. Make the engine's own planning questions expressible using the
same objects. Keep a small immutable proof/semantic kernel and
evaluation boundary; do not equate finite examples with universal
theorems. Treat inherited specialised solvers only as comparative
controls or explicit candidate operations with proof/semantic contracts.
Demonstrate this through mixed literal held-out-by-design evaluation,
independently chosen if available, with exact reference/verification,
construction origins, no manual task features and matched wall/work.
Do not claim full autonomous generality until that architecture and
evidence exist. No G2 undertaking unless Daniel requests it.

## Reproduction
From v185_development (Linux/Python, inherited optional numeric libs):
verify engine_frozen.sha256, inputs_frozen.sha256, learning_frozen.sha256,
training_harness_refrozen.sha256. Run python -m unittest discover -s tests
with PYTHONPATH=. . On a clean reproduction copy remove training/results,
knowledge.json and policy.json, then run audit/train_isolated.py, not
audit/train.py; PYTHONPATH=.:audit python audit/check_training.py. Timing
changes may change policy. For reproducing primary with frozen policy
and catalogue, remove results in fresh copy then PYTHONDONTWRITEBYTECODE=1
PYTHONPATH=. PYTHONHASHSEED=0 python audit/run.py. Score with
PYTHONPATH=.:audit python audit/score.py using published references.json.
Fresh reference generation uses historical references from v178; these
are already preserved in cases/references.json. All original raw records,
void training, corrected training, source/task manifests and results
are in full archive. Concatenate raw_archive/part-* in lexical order,
verify archive_index.json hash, extract, check MANIFEST.sha256.
