# PSolver CP85 — rebuilding discovery procedures

CP85 tests how much mathematical discovery survives removal of the CP83 and CP84 search engines. The standalone release contains neither engine. The new learner starts with an empty archive and a small integer language. It recovered stateful predictions, aggregation and composition of previously learned programs. In three runs it independently chose the divisor-sum model as a source when fitting integer partitions.

**The main finding is that the search procedures matter as much as the saved formulas.** The online system repeatedly made its own search worse on unfamiliar sequences. A later revision that allocated work across generators using recorded training tasks recovered much of the loss. There is no evidence here of unlimited self-improvement.

## What was removed and what remained

| Test | Result | Supplied structure |
|---|---|---|
| Remove the recurrence solver | Recovered Fibonacci and three-lag dynamics | Indexed reads of older output, arithmetic and three initial observations |
| Remove the range and filter solver | Recovered divisor counts and sums | Integer operations including remainder and comparisons, an accumulator and iteration from zero through the current index |
| Remove CP84 stream composition | Recovered the partition predictor from earlier discoveries | A generator can pair any two available array reads, including two different learned arrays. The output can be divided by a simple index expression |
| Disable initial generators after training | Newly generated procedures alone solved 7, 5 and 8 of 20 transfer tasks | The host still interprets the learned procedures |
| Extend beyond the original domains | Tested additional numerical families from linear algebra and probability | Only ordered integer observations were exposed |

There is no Fibonacci, divisor-sum or partition function in the learner. This is program synthesis **within a supplied language**. The VM, array access, loop semantics, initial generation rules, strategy edits, schedule search, scoring and stopping rules remain human designs. CP85 did not invent iteration from scratch. The old B infrastructure provides the portable object graph. The search uses tuples as working syntax and serializes programs, strategies, priorities, failures, proposed revisions and costs as B data. The Python interpreter and verifier are outside the editable state.

## How the loop works

Each observation prefix contains 12 integers. The first three seed execution. Search compares later observations against candidate programs and reruns a fitting program from its seeds. Each acquired model can refer only to earlier models. New models make failed tasks eligible for another attempt. A signed feature preference learned from observed search costs chooses which pending problem to address.

The learner compares successful programs, identifies shared structure and parameterizes differing subtrees. It transfers edit locations to new programs. A proposed replacement strategy competes against the current one on the current prefix and up to three recent successes. It must reduce the score without losing a previously covered example in that test. A plateau triggers a separate search for useful subtree replacements. The controlled runs recorded 69 local strategy proposals and accepted 39. Acceptance on recent problems was a poor proxy for transfer.

The follow-up lets the system synthesize eight bounded schedules over its acquired generators. A schedule can take a slice of each generator, then resume the remaining search. It selects by training coverage and candidate cost. Each replay restricts source access to models available before that training success. Templates themselves come from the completed training run, so this is training-set selection. The transfer labels never enter the selection function.

## Controlled evidence

Three task orders used the same 24 training prefixes. Each learned 23 correct models. Odd double factorial remained open. The transfer suite contains 20 other tasks. Every model counted below matched through index 40. The first six rows use a 3,000-candidate cap per independent request.

| Strategy | Original | Shuffle 85 | Shuffle 185 |
|---|---:|---:|---:|
| Initial generator order with acquired source bank | 4 | 4 | 4 |
| Online strategy after training | 4 | 4 | 4 |
| Copy prior expressions before initial search | 5 | 5 | 5 |
| Remove all initial generators | 7 | 5 | 8 |
| Also remove direct copies | 7 | 5 | 8 |
| Revised schedule | 7 | 8 | 8 |
| Online with 4× cap | 5 | 5 | 5 |
| Revised with 4× cap | 9 | 8 | 8 |

A cold solver with no acquired models scored 4, 6 and 9 at caps of 3,000, 12,000 and 90,000. The schedule revision was developed after examining the first transfer results. I then evaluated the frozen schedules on a separate **16-task follow-up**.

| Strategy | Original | Shuffle 85 | Shuffle 185 |
|---|---:|---:|---:|
| Initial order with source bank | 5 | 5 | 5 |
| Online | 1 | 1 | 2 |
| Revised | 7 | 7 | 8 |
| Cold, 4× cap | 8 | 8 | 8 |

The revised search used 30,174, 35,981 and 27,247 candidates on those 16 requests. The larger cold search used 125,781. Training cost 1,115,772, 763,644 and 1,123,108 candidates respectively, plus 102,667, 150,899 and 117,827 for schedule selection. These totals matter for one-off work. Candidate counts treat a loop and a simple arithmetic expression equally. They omit interpreter cost, bank reconstruction, scheduling and auditing. They cannot be compared to CP84's work units. The follow-up families were selected by the experiment author. Several share structure with training. Neither suite is a blind independent benchmark.

## Longer campaign

After transfer, one revised lineage received the remaining historical prefixes. The combined set has 70 distinct prefixes. CP84's 67 tasks include two labels for the same square sequence, and CP85 adds four distinct training prefixes. This is joint learning, separate from the frozen transfer tests.

1. The continued learner reached 55 correct models.
2. I added an exploratory extension that turns one- and two-level arithmetic contexts from successful programs into reusable generators. Without access to earlier program outputs it reached 56. With those outputs available as arguments it reached 58. Squaring a previously learned cube sequence yielded a sixth-power sequence. Reusing the clique sequence yielded a predictor for sums of cubes.
3. Reopening the remaining problems yielded a predictor for sums of fifth powers that used the new sixth-power model. The independent stack evaluator checked **59 of 70** through index 80. Eleven prefixes remained open after 194 recorded task events and 62 repair probes. Additional generator searches are recorded separately in lift.json.

On the original CP84 labels CP85 covered **57 of 67**, compared with CP84's 63 of 67. The training widths, order and budgets differ. CP85 is a removal experiment and currently has lower coverage. The remaining problems include distinct partitions, Bell numbers, central binomial coefficients, derangements, odd double factorial, the modular quadratic orbit, edge and permutation block counts, edge tricolorings, an offset fourth power and a fifth-power shell.

The last extension was added after seeing failures. The full run does not establish autonomous invention of its own underlying computation model. A finite match is evidence of prediction, not a proof for every input. No new trusted mathematical inference rule was added.
