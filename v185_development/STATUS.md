# V185 — G1 mission integration: result, 2026-12-15

Daniel explicitly redirected work to original **general solver G1**, not
Qwen amplification. This is a substantial integrated prototype, not
completion of general mathematical problem solving. The former default
and V184 branch are unchanged. Source and evaluation data frozen before
primary; all 312 requested runs returned, no external watchdog or
nonzero primary process exits, 13 internal worker timeouts; no worker
process failures. Reference and replay scoring: zero incorrect exact
claims/certified results and zero replay errors. No G2 experiment.

| Cohort | Control correct | V185 integrated correct | Control checked | V185 checked |
|---|---:|---:|---:|---:|
| 48 historical exposed general | 41 | 39 | 39 | 38 |
| 32 additional historical general | 25 | 25 | 25 | 25 |
| 16 new general | 15 | 15 | 12 | 13 |
| 24 V183 cuts incl. 4 infeasible | 24 | 24 | 24 | 24 |
| 24 V184 fresh/exposed cuts incl. 4 infeasible | 22 | 22 | 22 | 22 |
| 12 new typed construction contracts | 9 | 9 | 9 | 9 |

Controls: inherited general route, V184 obligation without catalogue
on cuts, and V185 empty-catalogue construction on new designs. The last
is an ablation, not a historical design baseline. General total 79/96
(82.3%) vs 81/96 (84.4%); verified 76/96 both. Whole mixed evaluation:
134/156 correct, 131 independently replay-checked correct; heterogeneous
controls 136/156 correct, 131 checked. Two paired losses and no gains
(D5 and G3, historical exposed; residual work consumed time, inherited
fallback timed out or had no result). General total CPU 201.50s
integrated vs 177.10s inherited, new 16 CPU 17.01s vs 21.58s; not a
general speed improvement. Paid work measured only for new residual and
construction paths; legacy work not counted comparably. All 75 unit
tests passed prefreeze and post-run, inherited original 80 exact inputs
converted without hints; 12 historical tasks overlap training. No
independent blind claim; 16+12 new tasks authored after source freeze.

## Genuine new mechanism
39 correct general answers via new symbolic residual DAG. Exact finite
substitution/identity as necessary continuation information (THEORY.md),
not a predefined feature pool. Example S6: 25 jobs, 3 machines, capacity
9 each, 3^25 = 847288609443 candidate assignments. Exact answer
148994166750, independently recomputed by multinomial enumeration;
2927 residual states, 5849 state reuses, 148176 paid units for
construction + equal replay expenditure; no domain-specific scheduling
algorithm chosen or supplied to this path. Prior engine also solves it;
this is evidence of a general representation, not new benchmark coverage.
30040 aggregate memo hits across correct integrated residual certificates.
New construction goal synthesises integer/bool/pair operations from
literal pointwise contracts; 9/12, no fixed expression size/arity limit.
Median, sorting pair, absolute-difference contract remain unresolved
at paid cap. The new general real quartic minimum also remains
unresolved (both arms); finite exhaustion is not a proof over reals.
Cut 38/40 feasible, all 8 infeasible; no new gain, 119446 paid vs
91755 V184 on 48 cut tasks.

## Persistent learning
Prior V184 catalogue 45 verified typed definitions; new training on 24
earlier literal tasks, two arms per task, 38/48 verified, 5 additional
objects (total 50). 570576 known paid work (excludes legacy unknown
work), 26.96s summed valid training worker wall. Training replay
reconstructed every promotion origin. No reference answers read.
Learned policy ranked empty construction first for every evaluation;
47 certified constructions, 8 obstructions; 5 failures tried reuse,
all unresolved. **No evaluated successful construction used a named
catalogue definition**; no evidence of useful transfer in this run.
The policy reuses measured payoff but does not invent new capabilities.
The general residual route does not yet consume the construction
catalogue as alternative representation/proof transformations.

## Freeze integrity and disclosure
Source fd0d72724c053c965dcb2fe92f2a0d6699c2f149.
Inputs 4a780d67f11e54118e46e15cec2899d5cf70dc3a.
Initial training freeze 1b66f274be61d8d0cecf8bc25dc9036a8795dbc9
VOID: inherited scheduler wrote generated plans into source, discovered
by pre-run checksum; primary never started. Original records preserved.
Restored original source, harness-only refreeze
c40e2f34fdd7e90496b65764b8c5106c9d4071cc; per-trial isolated retraining,
same exact work and outcomes, identical catalogue bytes, changed timing
observations. Final learning freeze f8632e0b232ebaf48b24ab3bdd06f8e37c0ab36a.
All source/input/harness/learning checks passed before primary and
source/input/learning passed after. One draft new statement's wording
was corrected to ask for the encoded count, before final input freeze
and any training/evaluation. Original draft manifest retained.
No engine logic modified after source freeze; audit/reference scripts
were authored after freeze, fresh references computed after primary.

## NOT IMPLEMENTED / limitations
Not a universal solver, not the completed G1 minimal core; one data
representation and unified controller, separate supplied executors and
proof rules still present. No unrestricted algorithm invention,
automatic discovery of arbitrary primitive semantics, broad symbolic
universal theorem prover, proof of infinite-domain completeness,
self-modification of evaluator/verifier/semantics, learned arbitrary
search/representation programs, learning new mathematical primitives,
or end-to-end cross-goal reuse of constructed operations in the general
residual solver. No independently blind problem set or Qwen result.
Whole historical Git repository verify.py/tag workflow not run in this
workspace; exact checked-in experiment tree/archive and inherited 75
tests verified. No default promotion. Legacy claim correctness is
separately graded; residual replay reexecutes the same deterministic
semantics, and independent reference solutions check answers.
