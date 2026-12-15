# V116 · a trustworthy, inspectable symbolic foundation (development checkpoint)

14 December 2026 · prepared for Daniel in the main project chat. Based on V115, main commit `7d1adfaa09524825b76bc6fddb1ed6c03bc7813f`. No held-out problem was read or used. Goals: G1, charter §2c and §2d. No G2 claim.

## Research question
Can a symbolic operation and its return obligation become objects the same engine can inspect, compose, save and check, without weakening the evaluation boundary? This is the first implementation step towards Daniel's self-application and symbolic extension direction (V15, V22, V26, V70, V105, V115). The present checkpoint does not claim autonomous procedure discovery.

## Changes
- `terms.py`: simultaneous capture-avoiding substitution, including quantifier domains (which are outside the binder's scope), fresh names avoiding existing variable and parameter names, and shadowing.
- `reasoning.py`: a small portable object representation for declared operations, conditional derivations and executable procedures composed of ordered operation calls. Exact round-trip for the supported term fragment. Structural equality, not mathematical equivalence. Three declared operations: substitution, single universal instantiation, composed universal instantiation. A replay checker reconstructs the expected result and membership premises; tampering is rejected. A proof from this layer is conditional on its premises, not a proof that the premises hold. Opaque Python and unsupported literal types are rejected rather than represented as misleading text.
- `termops.py`: V115's specialisation is now constructed via the above operation composition. Every instance is replayed; membership premises are kept and checked against the known/fresh members of S. Fresh names cannot collide with statement names. Unsupported/opaque or explicitly unbounded nested statement fragments conservatively fall back. Used symbolic instances are retained as structured evidence. The Boolean result still comes from the existing counting/CP-SAT algorithm, not a full proof checker for CP-SAT.
- `unbsearch.py`: exact syntax-led polynomial bounds using rational coefficients and integer root bounds, replaces the old float-based bound and interval rule in `Bounder` with a restricted exact affine fragment plus polynomial divisibility. An identically zero dividend now produces no bound. A constant nonzero dividend and linear divisor can use the exact absolute-value inequality. No cap or unsupported term is read as a proof. A finite truth-bound cannot truncate a universal quantifier and turn it true.
- `termops.py`: exact integer magnitude envelope before signed 64-bit vector evaluation; scalar fallback if not proved safe. Vector allocations are chunked. Small finite enumeration fallback when optional OR-Tools is absent (100,000-combination cap; returns unknown above cap). Empty sets handled; `spaces.py` permits empty unbounded integer subset enumeration to terminate.
- `spec.py`: do not narrow a top-level universal question by a necessary condition for its truth. `evaluate.py`, `run.py`: clear evidence per evaluation and preserve replayable conditional facts in a direct result/report rather than truncating them to display strings.

## Evidence
The original V115 bug reproductions are preserved in `runs/v116_development/v115_reproduction.txt`. Tests run using Python 3.12.16; NumPy present, OR-Tools absent.
- 17 focused development tests passed, including zero dividends, variable capture, shadowing, simultaneous and nested substitution, large exact bounds, universal quantification, round-tripping and tamper rejection, procedure composition, 200 generated range-filter comparisons, 45 finite set-oracle comparisons and polynomial-bound checks. No claim of exhaustiveness over symbolic mathematics.
- Small-case differential: unchanged encodings, 31 development files, 60 evaluation requests per version (caps 3/4, 2 seconds each; value problems once). Both versions: 48 done, 10 timeouts, 2 errors (O14 requires a real-domain adapter, not direct enumeration). All 48 jointly completed answers agree. One timeout partial differed; neither was decisive. This is a regression check, not correctness against independent solutions or a full-budget solver benchmark.
- Exposed M1-shaped cardinality-3 control: direct evaluation returned 4 and retained one replayable conditional derivation. No CP-SAT was used locally. Full 5-second scheduler test did not schedule direct evaluation and produced no answer; preserved. The 25-second scheduler control returned 4 (direct evaluation 0.224 s), with one conditional derivation replayed afterwards by the trace test. See demo results.
- Source files used for the primary test are hashed in `runs/v116_development/FROZEN_SHA256.txt`. The later demonstration fixtures are supplementary development checks, not part of that frozen differential.

## NOT IMPLEMENTED / caveats
- No full 20-problem 60-second regression, full M1 k=25 run, CP-SAT execution, Qwen or new holdout. Do not claim 19/20 for V116. Missing OR-Tools locally limits coverage.
- The proof layer replays the **symbolic instantiation** only. It does not independently certify the final bound, vector filtering, all cuts, CP-SAT infeasibility, the outer optimum, or the assumptions underlying other solver routes. Other inherited heuristic proofs and float interval propagation outside `Bounder` remain to audit. Affine bounding is intentionally narrower than the old generic interval propagation; coverage on other instances is unknown.
- Objects are inspectable, portable and composable, not automatically generated from failures. The V114 witness registry, obligation table, construction list, scheduler, cost and evidence rules are still supplied. The operation definitions and type tags here are declared; full type checking and symbolic proofs of legality/return for every verb remain open. The reduction still uses the same fixed set-recognition, up-to-two-fresh-elements strategy, and existing CEGAR settings.
- No generalized symbolic necessary-information analysis, arbitrary variable elimination, automatic lemma discovery, transport of proof objects, procedure synthesis from obstacles, or self-modification yet. No proof of completeness, optimality or minimal grammar.

## Next
V117: express necessary-information obligations and failures themselves as sequents/objects. Begin with the V70 divisibility example and V115 reduction (development only), aiming at automatically generating a valid symbolic specialization from a bounded-search obligation, rather than extending a hardcoded menu. Develop countermodel-guided constraints and strict distinction between failure-to-find and proof-of-impossibility. The V116 operation objects are the material of that search.

Credit: Daniel's direction; implementation and designed tests by ChatGPT. No historical archive modified.

## Reproduce locally

From the extracted repository root, enter `versions/V116`. With Python and NumPy installed:

```sh
python -m unittest discover -s tests -p 'test_*.py' -v
PYTHONPATH=. python tests/direct_demo.py
PYTHONPATH=. python tests/trace_demo.py runs/v116_development/demo25.json
sha256sum -c runs/v116_development/FROZEN_SHA256.txt
```

For a full regression use the repository's existing development harness and install OR-Tools in the test environment. The inherited `chain.sh` contains old environment-specific paths and is not a portable V116 driver. Run checks before changing the frozen sources. The generated scheduler plans are preserved under the run evidence, not as solver code.
