# V53 checkpoint

Start with [the unchanged strategy](RESEARCH_STRATEGY_GUIDE.md), [the report](V53_RESEARCH_REPORT.md) and [the next question](CONTINUE_FROM_V53.md). All examples are synthetic. No downloaded dependencies or model weights.

## Use the small explorer

Extract this checkpoint and open a terminal in the extracted folder. With Python 3.12 run

```
python explore.py example.json
python explore.py example.json --budget full
```

On Windows, py -3.12 can replace python. The example contains the 16 maps in hom 03. Each row lists the destinations from one point. R and S must have the same positive row count. Number points from zero. Save custom input under a new filename. For two copies of the three-point counterexample use

```json
{"R":[[0],[0],[1]],"S":[[0],[0],[1]]}
```

The default is 16 learned operation nodes. You can choose 4, 16, 64 or full. Full means the four-operation tree grammar in enumeration order, stopping when no ties remain. The printed expression ~ reverses, & intersects and * follows the left side then the right. The output lists all points satisfying each useful test and the newly separated pairs. Unresolved pairs may need a larger language or may be impossible. A small set is recommended because all pairs and intermediate relations occupy memory. The frozen library trained at size 16. Using it at other sizes is exploratory.

## Verify the study

Run `python replay.py` in the extracted checkpoint with Python 3.12 and assertions enabled. The script verifies hashes, recreates the study in a temporary directory and compares deterministic data with the originals. It uses the standard library only. Raw timings will vary. Running individual study scripts directly replaces their corresponding data and timing files, so do that only in a separate working copy.

- PLAN.md, PLAN.sha256 and FREEZE.sha256 document the design and implementation before test. COMPACT_PLAN.md records the later compact details and additional controls.
- grammar.py builds expressions, generators and row semantics. Tree IDs are zero based. Run `python -c "import grammar as g; print(g.name(9))"` to decode a test ID.
- study.py and controls.py run the locked comparison. orders.json includes selected packages, expanded steps, readable expressions and [new hits, remaining ties] counts. Training inputs regenerate from inputs(False) in grammar.py. Training timing is in training_ns.json.
- test.json stores all sources, rows as integer bit masks, split counts, first-witness certificates, timing-independent scores at 4/16/64, full random draws and selected traces. Each certificate gives an expression ID and a bit mask over lexicographically ordered unordered pairs. layers gives distinct semantic relations, attempted operations and separated pairs through each cost. testing_ns.json preserves per-instance timings in the same order. summarize.py produces scores.csv and the summary log.
- compact.py, audit.py and words.py provide additional proofs by computation, the path controls and independent checks. compact.json stores matrix columns as integers and the projected binary systems as rows, source equation counts and source widths. Summaries are [remaining ties, subsets enumerated, occupied answer patterns] at 0, 4 and 16. compact_ns.json reports matrix construction, assembly and elimination, tie counting, and direct checks in nanoseconds. paths.json contains the two path variants in test order. words.json gives [point, point, shortest word or null, transitions] for each raw tie on permutations.
- The previous full V52 continuation is supplied separately inside the V53 continuation. All earlier archives and negative results are preserved.
