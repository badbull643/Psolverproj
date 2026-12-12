# V70 · Reproduction

Start with the [report](V70_RESEARCH_REPORT.md), [proofs](V70_THEOREMS.md), [interactive lab](V70_Question_Lab.html) and [next step](CONTINUE_FROM_V70.md). The lab is a standalone local HTML page. It enumerates small ordered trees in the browser. Its counts differ from the research search.

In an extracted checkpoint, or the V70 directory of the master, run

```sh
python replay.py
```

Tested under Python 3.12.16, standard library only, assertions enabled. Reproduction verifies file hashes and stage commitments, works in a temporary directory and checks 12 deterministic records including the generated variation, traces, summaries in JSON and raw CSVs. Timings and console logs vary. If Node.js is available it also runs the 48 functional tests in test.js with a simulated document. Browser layout has not been visually checked.

## Stages

- [Primary plan](PROTOCOL.md), cases.py and inherited V69 files are fixed in PLAN.sha256. PROOF.sha256 includes proof.py. Execute python proof.py for proof.csv, proof.json and proof_time.json.
- [Follow-up](EXTENSION.md) and EXTRA.sha256. Run python extend.py to regenerate variation.py, then python follow.py for extra.csv, extra.json and extra_time.json. The base cases are exposed. The added cases are purposefully designed, not externally held out.
- [Post-score comparison](BASELINE.md) and CONTROL.sha256. Run python control.py for control.json and control_time.json. This substitutes exact polynomial degree checks into the same inverse implementation. The syntactic occurrence suggestion in the initial protocol would be unsafe in the presence of cancellation. We used actual dependencies of expanded polynomials.
- [Questions](QUESTIONS.md), QUERY.sha256 and [corrections](ERRATA.md). Run python question.py for query.csv, query.json, catalog.json, old.json, repair.json and query_time.json. The inherited folder contains unchanged V69 data and routines. The frozen files are hash-linked locally. There is no external timestamp.
- Run python audit.py, python summary.py and python timing.py to check and summarise scores. Run stand-alone scripts on a disposable copy if you want to preserve the manifest. The primary run and repetition study share the same per-task inputs. Six rotations of method order in timing.py yield the reported medians.

## Data layout and cost scope

Given data in proof.json are [L,R,observations]. An integer in a premise denotes a free coordinate among six. An integer in a returned expression indexes the supplied observation list, including index zero. A triple represents an operation and two ordered children. Clauses contain two legal example indices followed by the list of distinguishing observation indices. The list of legal assignments can be regenerated with proof.worlds. The degree tests try up to five values on each of six fixed lines. All of this construction, trial generation, inverse indexing, failed probes, verification and formula reconstruction takes place inside the timed solve calls. The primary bank itself took 1.83 ms to prepare. Raw times are nanoseconds. Initial arithmetic timing rows give total, initial tests, filtering and exact verification, the latter three included in total. Timing for the root decision beyond filtering is inside total. The division timer includes expansion, exact division and checking any quotient. Interpolation auditing is separate. Host timings are illustrative.

All arithmetic is exact. At screening points the largest absolute observation on the original non-refuted tasks was 1,030. A conservative bound for a four-leaf value is 8 times 1,030 to the fourth power, within 44 magnitude bits. In polynomial checking the sum of absolute coefficients is bounded by the analogous product bound with leaf norm at most three on these inputs (so at most 648 for a candidate). Regenerating the program uses arbitrary precision integers. It uses no floating point tolerance for identities. Variables and signs matter. The grammar is a tree with no free constants and no general division.

In query.json the fresh answers are indexed by dimension, relabelling, direction flag, wider-class flag and actual task. A bit in a matching mask refers to a pair in increasing lexicographic combinations order. The first two fields in each log row are the pair index and whether that pair is equal. Two more fields for catalogue methods name internal hypothesis indices. For need they are the proposed and selected rival, for other catalogue methods they are two available interpretations. Exit masks give two live alternatives at 12 and 64 for catalogue arms still undecided. A pair scan is charged for the full list even if equivalence reasoning could finish sooner. Closure and scan use no catalogue. The contradiction check is a separate logical filter control. It is not a noise robustness study.

Query timing rows are selection (including recording), simulated reply and outcome scoring, in CSV order. Bitsets have at most 18,787 hypothesis bits and matching masks at most 496 bits. The fresh presentation, pair and coordinate preparation took 0.31, 0.44 and 0.24 ms respectively across six presentations. The common catalogue setup includes precomputed incidence and weight masks as well as basis orders, some of which particular strategies would not need on their own. This is shared implementation cost, not an intrinsic requirement for those policies. Coverage budgets count only paid answers. Both builders were run on the obligation predictions, with all gate costs in repair.json and query_time.json. Independent audits, file serialisation, report preparation and the human choice of presentations and vocabulary are outside solver time.

The original V69 checkpoint, prior sources and earlier negatives are nested inside the master. The V70 checkpoint is sufficient to rerun these experiments.

One auxiliary audit assertion originally assumed unrestricted closure always attained the minimum number of labels. Checking the logs showed 752 redundant early inequalities across its runs because later equalities can identify their endpoints. The audit now checks the equivalence classes and verifies that all pairs of final classes have negative evidence. No strategy or output changed.
