# CP91 | What should the solver record?

PSolver selected its own recording points in two of three runs. All three learned policies separated all 36 larger pairs. Swapping measurements among previously tested equations preserved that coverage in every repeat. The experiment shows that PSolver can select and execute observers. It leaves open whether the chosen measurements carry useful information specific to individual equations.

## Run

Use CPython 3.12 from the repository root. Verification repeats discovery, checks selective instrumentation against full collection and compares the entire saved result byte for byte. Omit --verify to regenerate it.

    python3 CP91/run.py --verify
    python3 CP91/solve.py CP90/demo.json --seed 91

The second command restores the chosen B program, collects only its selected observations on the archived calibration tasks and applies the resulting order to a JSON array of CP88 separate jobs. Seeds 90, 91 and 92 are available. A null witness means a bounded miss. No change to the default solver.

## What was supplied

I chose the instrumentation boundary (CP88 check, truth and nested functions), return events, grouping by candidate, candidate position, a constant one, generic arithmetic, the training objective and the resource limits. The discovery arm has no named trials, hits or reads inputs. The CP90 comparison and a post-run diagnostic still use CP90's observations.

[probes.py](probes.py) uses local PY_RETURN hooks. For each observed return shape it enumerates numeric leaf paths and a constant stream. Each stream can be folded left with any of CP90's eight arithmetic operators, starting with the first value and defaulting to zero when absent. The 64 generated descriptions produced 29 distinct training columns. Equal columns share the least frequent source, breaking ties by description. This is a bounded language of observations. Discovery initially monitors all eligible returns. A selected program subsequently activates only its own sources and updates only its requested folds.

[run.py](run.py) uses the CP90 B editor to compose these measurements into ranking programs and edit itself. CP90 gained optional arguments for the terminal vocabulary, ranking function and duplicate editor slots. Defaults preserve its original replay. Each arm uses six rounds and 792 policy evaluations per seed including repeats. Selection prioritizes training coverage, then estimated work. Ranking includes a charge per selected fold per return. The CP90 arm retains its original cost model. Discovery, calibration, interpreter, checking and installation costs are not fully priced. No timing advantage is claimed.

## What happened

The calibration and selection data are the same 24 order-4/5 jobs used by CP90. The cold run tries 1,377 equations across those jobs. All policies freeze before testing on the same 36 order-6/7 jobs as CP90. This is a repeated comparison, not 108 independent problems. Each job allows 96 checks from the same 473 candidates. Unmodified cold search solves 28.

| Seed | Position alone | CP90 fields | CP91 | CP91 checks | CP91 table reads | Monitoring and ranking charge |
|---|---:|---:|---:|---:|---:|---:|
| 90 | 32 | 32 | 36 | 731 | 124,169 | 137,490 |
| 91 | 32 | 30 | 36 | 834 | 90,079 | 11,268 |
| 92 | 36 | 36 | 36 | 880 | 133,506 | 12,298 |

- Seed 90 observed 131,814 returns from the inner expression evaluator. For each candidate it subtracted subsequent values from the first, then subtracted candidate position. This is expensive and depends on numeric element labels.
- Seed 91 observed 1,377 checker returns. It summed the second table's truth values and folded subtraction over constant ones. For a candidate tried n times the latter equals 2 minus n when n is positive, and zero otherwise. Removing the truth sum alone still solved 36, with 794 checks and 80,391 reads. Removing the other fold dropped coverage to 32.
- Seed 92 chose no instrumentation. Its arithmetic on position alone matched the position-only control's test checks and reads.

## Did the values matter?

For both recording policies, zeroing all measurements or substituting a simple tried flag reduced coverage to 32. Shuffling complete measurement rows across all 473 candidates gave means of 34.9 and 29.85 over 20 permutations. This also changes which candidates appear unobserved.

A follow-up kept the 96 tried candidates fixed and shuffled only among them. All 100 permutations per recording policy solved all 36. Mean checks and table reads were 825.91 and 96,684.5 for seed 90, and 643.26 and 90,270.35 for seed 91. Neither original ordering consistently improved both measures. A useful next test would vary the initial candidate order before calibration to separate properties of the equations from their position in the stream.

[results.json](results.json) contains the discovered vocabulary, event counts, B states, editor contests, scores and interventions. Test rows are [winning zero-based candidate or null, checks, reads]. The within arrays contain [solved, checks, reads] per permutation. Intervention scores exclude ranking charges. All positive witnesses go through the CP90 independent audit.
