# V55 checkpoint · Sharing variables

Start with [the strategy](RESEARCH_STRATEGY_GUIDE.md), [report](V55_RESEARCH_REPORT.md), [interactive lab](V55_Witness_Lab.html) and [next step](CONTINUE_FROM_V55.md). The lab is self-contained. Open it in a browser and switch between the four rules. No installs or network connections are needed.

## Offline explorer

Extract this checkpoint, open a terminal in its folder and run the following under Python 3.12 with assertions enabled.

```
python explore.py example.json
python explore.py example.json --cap 7
python replay.py
```

On Windows py -3.12 can replace python. The explorer uses only the standard library. It is a small exact symbolic tool, independent of Qwen. No grades or model weights. For a custom task copy example.json under a new name. Each of positive and negative is a nonempty list of systems. Give A and B an equal positive number of rows within a system. Each row lists all zero-based destinations from one state. The root is 0. Duplicate row entries have no effect. Example systems may have different sizes.

The answer includes a shortest rule where found and one assignment per positive system. x0 is fixed at the root. Each other variable is existential. Different variables may coincide. An impossible output supplies a zero-based negative index, ordered product vertices and the image state for each vertex. The map preserves every labelled edge and the root. A feasible answer above the cap is distinct from an impossibility result. The optional atom cap ranges from 1 to 10. The default --limit 100000 bounds the number of subsets considered, excluding product construction and unbounded decision. Start small. Neither the product nor the solver has a general polynomial time or memory guarantee.

## File guide

- PLAN.md and FREEZE.sha256 give the bounded design and frozen implementation. language.py contains generation, syntax and backtracking. product.py implements product, simulation, homomorphism and elimination. study.py generates train.json, patterns.json, orders.json and test.json. Run replay.py in a temporary copy if you wish to regenerate data manually. Individual scripts overwrite outputs in the current directory.
- Each stored matrix uses integer bit masks. Bit j in M[a][i] denotes the edge of type a from state i to j. A is 0 and B is 1. Pattern triples are [source,action,destination]. Examples start with the positives. Indices in ok refer to patterns.json. first is [one-based rank, zero-based pattern index] or null. The product's state list indexes the witness edges in solution. Every unbounded product-to-negative map or failure and simulation set is stored in U.
- EXTENSION.md and extension.py cover longer cases and the one-reuse check. audit.py verifies certificates, assignment switching and rank costs, generating patterns_by_task.csv and scores.csv. A blank opt means impossible. Minvars and maxvars refer only to bounded successes. The switch and forced columns mean some or every shortest rule has a forced equality change. The unseen flag checks overlap with successful training patterns. An absent bounded solution is excluded from all three claims.
- extra.py and sharp.py run retrospective controls and the faster specialised solver. hybrid.json is the full task-by-task answer file. Timing JSON files use nanoseconds. extension_ns.json records the longer cases then the one-reuse analysis. Other timing lists are repeated measurements. The lab uses the same data as example.json.
- TRANSFER_PLAN.md, TRANSFER_ATTEMPTS.md, their separate hashes, and TRANSFER_REVIEW.md preserve the olympiad exercise. The continuation ZIP includes the V54 archive byte for byte.
- replay.py checks hashes, rebuilds deterministic files in an isolated temporary folder, compares results and tests the lab data. Timings vary. Internal hashes record integrity without establishing external registration or peer review.
