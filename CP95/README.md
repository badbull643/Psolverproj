# CP95 | Discovering relationships that survive representation changes

PSolver found a nonconstant measurement that survives arbitrary reordering of observations and one-to-one replacement of their numeric labels. It also found two closely related measurements. The learned way of using them was more fragile. The default solver stays unchanged.

## What emerged

The first surviving B expression compares every ordered pair of readings from a single anonymous operand and adds the comparison results.

    add over pairs (x < y)

Its output counts unordered pairs of positions with different values. For example, [3, 3, 7, 2, 2, 2] produces 11. The demo renames the three symbols and shuffles the six entries. It still produces 11.

Here is my explanation after inspecting the result. Each unequal pair contributes one in exactly one direction. Equal pairs contribute zero in both directions. For n observations with symbol frequencies c, the result is (n² − sum of c²)/2. Neither rearranging positions nor applying a bijection changes it. The subtraction fold returns its negative because the first comparison is a self-comparison. The maximum fold detects whether there is any variation. These are three outputs from one underlying relationship. PSolver constructed the expressions and compared them empirically. The algebraic explanation was not supplied to the program.

## What the experiment provides

- [views.py](views.py) records each of CP94's 20 operand leaves on CP93 stopping states and supplies only anonymous columns. I chose the observation boundary, the ordered-pair iteration, arithmetic language, four folds, reversible transformations and exact agreement test. I did not supply an equality count, frequency histogram, preferred variable, desired ordering or target expression.
- CP90 B edits generate alternative programs for reordering slots, rows and numeric symbols. Sorting by each program's outputs gives a permutation. Integer labels are recoded before probes see them. This preserves the information in the traces. It does not claim that changing the operands inside arithmetic would preserve the computation. Only the external evaluator uses the decoder for pairing and execution.
- [discover.py](discover.py) tests 3,496 map-and-fold expressions on four 36-row panels, each with the original and four generated encodings. All corresponding outputs must agree, with variation among operands on every panel. Six expressions pass. Three output vectors remain after removing duplicates.
- [experiment.py](experiment.py) tries 6,154 B ranking expressions over the surviving outputs and constants. It selects by mean best CP93 cost across six rounds of CP94 search on eight encoded training games. The scorer only decodes the proposed slot order after ranking. Equal scores keep the supplied order. The frozen CP94 method gets 144 proposals per game after the shared initial archive.
- On 24 new games with 48 rows, each tested under both shared and independent random codebooks, **each of the three probes agreed on 960 of 960 operand comparisons**. These are repeated transformations of archived data. The 13 constant leaves remain indistinguishable to the probes. Stable measurement does not imply that the whole operand list can be reconstructed.

## Where the rule failed

The first ranker effectively sorts by the negative remainder of the second measurement modulo 16. The score survives relabeling at a fixed sample size. Adding more observations changes the count. On the initial 48-row comparison it placed a read or update counter first every time. Mean final search cost was 1,832.64, compared with 1,824.62 for shuffled CP94 and 1,826.91 for reassigned probe values. Lower is better.

[transfer.py](transfer.py) is a follow-up after seeing that result. It trains another ranking program with panels of 24, 36, 48 and 60 rows. Using the same 24 paired trials at each size below, the two programs placed the calibration step variable first this often. This variable mattered in CP94 and its identity was never a training label.

| Test rows | Original | Varied training | Shuffled cost | Original cost | Varied cost |
|---|---:|---:|---:|---:|---:|
| 36 | 19/24 | 9/24 | 1,833 | 1,744 | 1,805 |
| 48 | 0/24 | 11/24 | 1,833 | 1,833 | 1,785 |
| 84 | 18/24 | 11/24 | 1,833 | 1,760 | 1,798 |

## Full CP94 budget

[deployment.py](deployment.py) uses all 192 training rows, private random codebooks, six paired search seeds and 4,608 proposals per method. The ranker trained on varied sizes placed the step variable first in all six runs. The original placed last_checks first in all six. The scalar evaluator checks every selected stopping program against the vectorized scorer. Only then do 24 fresh schedules run on the same 36 larger jobs.

| Method | Synthesis cost | Deployment cost per solution | Coverage |
|---|---:|---:|---:|
| CP93 generator on shuffled leaves | 1,819 | 6,293 | 83.67% |
| CP94 on shuffled leaves | 1,910 | 6,183 | 84.51% |
| CP95 original ordering | 1,828 | 6,198 | 83.99% |
| CP95 varied training | 1,797 | 6,144 | 83.98% |

The varied version beat shuffled CP94 on cost in two of six paired deployments. Its 0.6% mean saving came with 0.53 percentage points lower coverage. CP93 logical costs include calibration and deployment work and exclude learning, pairwise probe computation and search for the ordering. These results do not establish an end-to-end speedup or general improvement in recursive search.

## Replay

Run from the repository root with CPython 3.12 and NumPy. Omit --verify to regenerate each output in sequence.

    python3 CP95/experiment.py --verify
    python3 CP95/transfer.py --verify
    python3 CP95/deployment.py --verify
    python3 CP95/demo.py 3 3 7 2 2 2

[Discovery and initial tests](results.json) · [Sample-size follow-up](transfer.json) · [Full-budget deployment](deployment.json)
