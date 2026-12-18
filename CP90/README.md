# CP90 | Can a search editor improve itself?

CP90 is an opt-in experiment on the finite equation search in CP88. It changes the ordering of candidate equations and the procedure that edits ordering programs. The default solver is unchanged.

Run with Python 3.12 from the repository root. The first command repeats the experiment and checks the saved result byte for byte. Omit --verify to regenerate results.json. The second runs a saved program on new CP88 separate jobs. A null equation means a bounded miss.

    python3 CP90/run.py --verify
    python3 CP90/solve.py CP90/demo.json --arm adaptive --seed 90

## What ran

The original reset session on identical singleton tables exposes the 473 distinct candidates available in six slices. All programs receive this same precomputed pool. The initial B program ranks by index. On all 60 archived separation jobs the runner checks agreement with CP88's first 96 trials up to success, including the witness and cell reads. Every distinct positive trial is audited using CP88's second interpreter.

On the 24 jobs of orders 4 and 5, the initial search records B graphs of tasks, trials, costs and outcomes. Each equation gets its original index, trial count, hit count and total reads. These features are frozen. A single ascending stable sort serves a whole batch. No lookup of test outcomes or task-specific reranking is available to the program.

The initial B editor graft(u,v,w,z) uses four random integers to select a site, a constructor and two operands. It calls the existing lab.sites and lab.put tree operations. Subtrees can be copied or combined with arithmetic and comparisons. The editor can act on its own four argument expressions using the same interpreter and graft operation. Its root type stays fixed. Selected editors generate their successors in later rounds. No target equation, preferred position or winning expression was supplied.

Six rounds compare the parent with 32 offspring per editor. Adaptive runs also try up to three distinct self-edits on the same draws. Selection maximizes solved jobs then minimizes reads + checks + a batch ranking charge of pool size times (expression size + bit length of pool size). Editor ties use aggregate offspring performance then incumbent order. Expressions are limited to 31 nodes, with saturating integer arithmetic and protected division. The features, primitives, graft semantics, selection rule, budgets and verification remain human-designed. This is bounded self-editing of search, not general rewriting of PSolver.

## Results on 36 jobs of orders 6 and 7

| Procedure | Seed | Solved | Checks | Table reads |
|---|---:|---:|---:|---:|
| CP88 reset | — | 28 | 1,736 | 86,308 |
| Fixed editor | 90 | 36 | 641 | 94,549 |
| Fixed editor | 91 | 30 | 1,467 | 112,610 |
| Fixed editor | 92 | 30 | 1,313 | 113,352 |
| Adaptive | 90 | 32 | 723 | 80,150 |
| Adaptive | 91 | 30 | 1,467 | 112,610 |
| Adaptive | 92 | 36 | 1,543 | 237,802 |
| Matched fixed | 90 | 36 | 641 | 94,549 |
| Matched fixed | 91 | 30 | 1,283 | 114,285 |
| Matched fixed | 92 | 30 | 1,313 | 113,352 |

After the initial runs I added two controls. Matched fixed spends the same number of policy evaluations per round as adaptive on independent additional edits (759, 792 and 792 evaluations total by seed, including repeats). Random permutations averaged 30.39 solved and 183,120 reads. 22 of 100 solved all 36. These are repeated comparisons on the same archived jobs.

Seed 90's adaptive editor evolved a rank equivalent to reads divided by hits (zero divisor replaced by one), minus the maximum of index and reads. It solved four more than reset with fewer reads. Seed 92's editor changed itself repeatedly and its training coverage progressed from 19 to 22 to 23. Its final policy covered all larger jobs at high cost. The matched comparison gives one win, one tie on coverage and one loss. There is no consistent advantage from editing the editor.

Training alone charged about 40–46 million logical reads per adaptive run. Caching avoids repeated physical checks. The cost proxy excludes pool construction, graph construction, editing, auditing, interpreter overhead and cache management. No end-to-end speedup is established. This comparison uses cold starts with a larger precomputed pool than one CP88 slice would normally build. It does not compare against CP89's persistent retrieval campaign.

[results.json](results.json) contains B states, training features, hashes, round winners, editor contests, logical training totals, random controls and test rows [zero-based winning pool index or null, checks, reads] in archive order. The full trial graph is regenerated and checked by digest.
