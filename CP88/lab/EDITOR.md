# PSolver | Editing the editor

The editor can now retain and execute new combinations of existing grammar changes. On the two four-element panels, combining edits resolved 63 of 64 selected conflicts. Ordinary breadth-first exploration of grammar states resolved the same 63. The additional capability is an executable record of how to change a generator. Blindly using the saved record first increased work. No new primitive was invented. This remains a standalone experiment.

## What runs

The original task labels each operation table by whether closure implies transitivity for every subset, as in SELF_EDIT.md. The second task asks whether F(x,F(y,z)) equals F(y,F(x,z)) for every triple. The learner gets a table and a Boolean, without the target formula. For a supplied generator, compute the entire vector of universal equation verdicts on each table. A group with both outcomes triggers a B request to distinguish two tables. At most four evenly spaced examples per side are crossed in each group. This deterministic sampler is order-sensitive. All-identical labels suppress the trigger. A solution is a single equation whose truth differs across the pair. It need not predict outcomes on any other pair. No logical conclusion about an entire domain follows from solving a request.

The existing grammar has name category V and term category T. The initial editor compiles the available changes into B programs. Clone appends a fresh terminal. Write changes a category reference at an existing address. Both invoke the prior edit implementation. A supplied composition operator substitutes one program for the input of another. With the watched depth capped at three instructions, a search can retain an intermediate that has not yet separated the pair and try applying another instruction to it. New successful composites can be promoted into a four-entry FIFO bank for later requests. The original primitives remain reachable. Inapplicable scripts fail closed. The interpreter, edit primitives, composition, task trigger, memory policy and budgets are all external.

The fitted bank in editor_bank.json contains one program. It rewires the left operand to T, then the right operand to T. From F(V,V) it produces F(T,T). This is a stored procedure rather than a single output expression. For example, requests 22 and 26 (zero-based) during fitting needed the test F(x,F(x,x)) = F(F(x,x),x). Neither single rewire produced both terms. The bank is separate from the active grammar. An episode evaluates each script from the episode's starting grammar. Frozen memory is a priority list. Fallback can still apply the original breadth-first procedure. The editor is extended with composed routines, but the host's rule for making a composition remains fixed.

## Training and continuous run

All 19,683 three-element tables produced seven mixed groups and 112 sampled requests. Single edits resolved 107. Direct breadth-first and program composition each resolved 109, with 265 distinct grammar tests counted across requests and 8,040 equation comparisons in either arm. Learning reused a saved program 88 times and achieved 109 with 171 grammar tests and 7,190 comparisons. These are within-stream results. Three cases remained unresolved.

In the persistent run the engine takes the first solvable request, commits its edited grammar only if all previous observations remain expressible, and regenerates its requests. This run spent three grammar edits, one at each successful step. It did not require a composite for any one commitment. The minimum number of errors forced by indistinguishable signatures fell from 1,208 to 951, 485 and 447. At the third stage 65 requests were tried before success. The recovered final grammar was identical to the prior checkpoint. This result does not demonstrate an advantage from the editor layer. The residual 447 measures classification ambiguity across tables, not 447 separate requests.

## Four-element transfer

Freeze history fddc609 preceded evaluation. All 4,096 conservative operations on four elements were used. Conservative means every result equals one of its inputs. Two mixed groups per task produced 32 requests each. Both panels use the same tables and may reuse pairs. These are 64 requests, not 64 independent mathematical discoveries.

| Method | C1 resolved | Commuting resolved | Grammar tests | Equation comparisons |
|---|---:|---:|---:|---:|
| One primitive only | 11 | 12 | 169 | 5,485 |
| Direct breadth-first | 31 | 32 | 260 | 12,894 |
| Compose through neutral edits | 31 | 32 | 260 | 12,894 |
| Frozen bank only | 11 | 12 | 64 | 5,841 |
| Frozen bank then fallback | 31 | 32 | 277 | 17,721 |

The common maximum is 11 distinct grammar tests per request, with two applications per term. The one-step and frozen-only arms exhaust their options sooner. A second cap of three tests yielded 23 total successes with or without frozen priority. Counts distinguish a tested generator from the individual equation comparisons it requires. They exclude bit-mask precomputation, generation, sorting, memory and all training. Direct search made 420 primitive transitions and composition executed 371 primitive instructions plus 579 grafts. No runtime superiority is claimed.

The C1 miss was retained. In a separate diagnostic I selected the reachable grammar with the largest term bank under the original budget and raised the term budget externally. A term-function comparison found a separating equation after testing 110 terms at budget three. Let q=F(F(x,y),z). The equation is F(q,x)=F(q,y). It was true on the first table and false on the second. The program did not choose to increase the budget. See residual.json.

## Negative transfer and reuse of misses

The additional five-element test was designed after observing the cost regression (ADAPTATION.md). There were 1,926 distinct tables and 24 requests per task. Each method solved every request. Total equation comparisons across the two tasks were 6,903 cold, 9,038 frozen-first, 6,763 for the prior full grammar program, and 6,606 for recent-first in the original order. A single shuffle changed recent-first to 4,853. The original C1 stream alone worsened from 4,131 to 4,558 under recent-first. No consistent winner has been established. Recent-first uses a supplied move-to-front policy. The two orders repeat the same requests.

In a post hoc experiment, the first four distinct programs that had failed to distinguish their original training pair were archived, then reloaded. Alone these resolved 23 of the earlier 64 requests. Trying one additional graft between archived programs yielded 63, with 12,518 comparisons versus 6,100 before grafting. Each added success needed a combination since all stored components had already been tried. The four included all three initial primitives and one two-step program. Thus the archive effectively reconstructed much of ordinary search. It does not establish that indiscriminate retention helps. The experiment held the archive fixed after four distinct misses and did not use cold fallback.

## Reproduction

Python 3.12, standard library. Run the following from the extracted directory in order.

1. python3 editor_lab.py regenerates editor_fit.json and editor_bank.json.
2. python3 editor_test.py checks the frozen bank on both four-element panels.
3. python3 unresolved.py inspects the retained miss.
4. python3 editor_adapt.py checks the five-element follow-up.
5. python3 editor_retention.py checks original failures and their later use.
6. python3 editor_audit.py replays all four training arms, generated requests and grammar commitments.

The output files are compared with the saved records. Request indices refer to deterministic enumeration in each script. The earlier 25 suites are retained. No change to upstream GitHub or the integrated engine. Keep the direct search control and the negative transfer evidence. A useful next test is whether an informative observation about a new request predicts when a saved procedure merits its cost, including comparison against the cost of just running direct search.
