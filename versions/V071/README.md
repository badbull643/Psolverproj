# V71 · Navigation and reproducibility

Read the [report](V71_RESEARCH_REPORT.md), [proofs](V71_THEOREMS.md), [interactive example](V71_Conflict_Lab.html), [claim ledger](CLAIM_LEDGER.tsv), [transfer](TRANSFER_REVIEW.md) and [handover](CONTINUE_FROM_V71.md). The HTML page works locally. Its JavaScript was exercised with a simulated document. Browser appearance has not been visually checked.

## Replay

Extract the checkpoint or open V71 inside the master. In that directory run

```sh
python replay.py
```

Use normal Python with assertions enabled. Tested under Python 3.12.16, standard library only. Node.js is optional for testing the HTML example. Replay checks all stage commitments and the current manifest, runs in a temporary directory and compares the seven deterministic files. Runtime can be around one minute or longer on a slower host. Timings and console logs vary. The hashes are local records, with no external timestamp.

## Record map

- [Primary plan](PLAN.md), cases.py and PLAN.sha256 record tasks and seeds. CODE.sha256 adds engine.py and run.py. The engine receives only the task type, resource dimensions, test count and rows. A row holds an observation mask and an allowed resource mask. Resource bit n·i+j denotes the directed edge i to j or the corresponding bipartite edge. Test bit zero is the first test.
- Run python run.py for inputs.json, scores.csv, solutions.json and times.json. Each solution record holds an output, a list of supporting conflicts and work counters. A no result gives a bitmask of indistinguishable rows. Fixed outputs contain the chosen test mask and lookup. Adaptive leaves hold an object mask. Internal nodes hold a test index and two children in bit order. A packed record gives a block, reference reply mask and list of pairs containing the conflict row mask and its test requirement. Each run checks feasibility before scoring.
- Run python audit.py for audit.json. The separate checker uses direct object lists on the main bank, including all simple routes and permutations. On stress graphs it uses a representative for each triple-choice pattern, verifies actual outputs and certifies the lower bound. The graph census ignores arcs not on any simple source-to-sink path. Run python summary.py to regenerate the work and timing summary shown in summary.log.
- [Second plan](SECOND.md) and SECOND.sha256 commit the diagnostic. Run python secondary.py then python audit_second.py for further.json, second.json, second_time.json and extra_audit.json. The console summary is in extra.log. The larger-child-first comparator caches failures monotonically. The specialist uses exact assignment by subsets and a nonnegative shortest-path search. All special cases include checks and fallback.
- The [transfer selection](TRANSFER_PLAN.md) and [initial arguments](ATTEMPTS.md) are separately hash-linked by SELECTION.sha256 and FIRST.sha256. The [review](TRANSFER_REVIEW.md) and [related methods](SOURCES.md) identify sources. Transfer attempts are written mathematics, outside the Python replay.

Running individual scripts in the original directory will replace timing files. Use a disposable copy. The primary timing arrays have one construction and one returned-answer check in nanoseconds per rotation. Each arm starts with the raw in-memory task table and builds its own caches. The initial feasibility pass is charged even when an arm stops immediately. Timed work includes reading the table, class formation, unsuccessful choices, shrinking, path or matching construction, recording the explanation, reconstruction and feasibility checking. The main bank has up to 11 observations, 25 rows and 25-bit resource sets. The stress bank has up to 21 observations, 21 rows and 729-bit masks. The larger enumerated selection formulation grows exponentially with group count. Matching and path representations avoid this expansion.

The primary table generation took 8.97 ms before the rotations. Input generation, disk I/O, independent verification of optimality after scoring, manual formulation and the literature comparison are separate from the quoted construction times. The timed verifier checks that returned plans always work or that a stated indistinguishable block has no solution. Verifying optimality independently takes additional work. No pricing of a physical observation is assumed. Query counts are worst-case along one deployment, while construction times measure making a reusable plan.
