# CP102 — Which internal changes caused a different answer?

CP102 is an intervention study in the full predictive PSolver workspace. It revisits every CP101 pair in which at least one external grade or the number of correct hidden panel labels changed. This selects nine out of 38 pairs. Results describe these nine cases only. Deployment remains with CP100.

## Reproduce

Use CPython 3.12 with NumPy from the repository root.

```sh
python3 CP102/run.py
python3 CP102/diagnose.py
python3 CP102/refine.py
python3 CP102/refine.py remix_151
python3 -m unittest -v test_psolver CP98.test_engine CP99.test_router CP100.test_predictive CP101.test_branches CP102.test_effects
```

The first command accepts an order or a named decision such as `original_39`. It repeats the complete live campaign and checks its event digest against CP101. Existing output files must reproduce byte for byte. The extra refinement of `remix_151` examines a positive result selected after the main experiment.

## Intervention

1. Replay the CP100 engine to the decision, then make an independent copy that once takes the other option. Both paths keep learning. Drain the rest of the current block on each side, including any requests submitted after the fork. Check that both queues are empty and external request histories agree.
2. From this boundary replay the same next 49 requests on each original state. Check the endpoint grades and the alternative event digest against CP101. Exchange all supported components in both directions as a positive control. All mutable learning data are cloned for each run. Immutable interned objects share one arena.
3. Detect differences in state and replay the block after moving each candidate component alone from the alternative into the live state and then from the live state into the alternative. No state from one replay is reused to train another. All later search, verification, memory updates and policy selection are enabled.
4. For each changed external outcome, record whether transferring the component reproduces the alternative grade and whether restoring it recovers the live grade. A paired result requires both. Report one-way effects and effects on previously unchanged grades separately. An exact match requires every task grade and the panel label count to agree. Matching grades can still come from different programs.

The groups are engineering choices that keep linked data consistent. No expected component-to-outcome mapping is supplied. Candidates include finite retrieval memory, solved programs with the library derived from them, reflection votes, the search method and its receipt, sequence state, proofs, local learning banks, routing, the evaluator and observation history. Banks and routing move together if their version clocks differ. A differing log can trigger a test even when the effective policy is unchanged. Only replay establishes a measured effect.

The diagnostic sees held-out results after execution. It never feeds them to the running solver. Identifiers like `integer/13` mean the 13th external integer request of the measured block. A miss becoming a wrong answer is a grade change with zero gain in correct solutions. A panel's status and its hidden-label count are related measurements, not independent tasks.

## Finer tests

For the earliest affected decision in each order, the diagnostic prioritizes the component with the most paired grade effects, then one-way effects, breaking ties by name. It tests smaller units where supported. These include edits to acquired solution records with the library rebuilt, evaluator expression versus training state, and published versus currently deployed policies versus scheduling history. The deployment group includes pending comparisons and their prediction records. The evaluator experience group includes examples, count, generator state and proposal count.

These tests establish sensitivity to particular state replacements in a deterministic run. Different components can have overlapping effects. A one-way effect depends on the surrounding state. A failed single-component test cannot rule out interactions or later effects beyond the 49 requests. Hybrid states are experimental copies and need not have arisen in a natural training history.

## Findings

Across 49 component comparisons, each performed in both directions, seven of nine selected cases had at least one paired effect. In five cases a single component reproduced and reversed the entire grade vector including panel coverage. All 18 whole-state swaps matched the opposite endpoint's event digest. The live campaigns retained their CP101 event digests.

| Original difference | Changed outcomes | Reproduced and reversed by at least one group |
|---|---:|---:|
| Gained a correct integer answer | 3 | 2 |
| Lost a correct integer answer | 14 | 11 |
| Changed integer grade without gaining or losing correctness | 2 | 2 |
| Lost a verified panel | 1 | 1 |

These counts refer to interventions and request positions. They can include the same task across different histories. Multiple components can explain a single outcome. A positive effect means the alternative policy history improved the grade relative to the live one.

### What the smaller interventions showed

* **Stored solution structure.** At [original step 39](detail_original_39.json), the two histories solved the same two earlier problems with different programs. Swapping both solved records and rebuilding the reusable library reproduced five later integer misses. Restoring the two records recovered all five. Swapping only the tenth solution from `1 + (x + x)` to `x + (x + 1)` caused four of those misses, and restoring it recovered all four. The ninth solution changed from `x * x` to `(x * 1) * (x * 1)`. Alone, that swap caused three misses and recovered none in reverse. The effects overlap. The programs agree algebraically, while the learned templates differ. This does not establish a general preference for either expression.
* **Search method.** In the same [original run](original_39.json), transferring the search method and its receipt caused the panel regression, and restoring them recovered the panel and 38 correct hidden labels. The acquisition swap left those grades alone.
* **Evaluator experience.** At [shuffled step 65](detail_shuffle_65.json), exchanging the evaluator's training state flipped one held-out integer outcome in both directions. Exchanging only its current scoring expression and sign recovered the answer in reverse but did not induce the loss in the forward direction.
* **Deployment.** At [remixed step 151](detail_remix_151.json), exchanging deployed policies and pending comparisons turned a miss into a correct integer solution. The reverse swap removed it. Exchanging published proposals alone or scheduling history alone did neither. At [remixed step 132](detail_remix_132.json) the deployment swap worked in only one direction.

[effects.json](effects.json) gives all per-outcome attributions, one-way matches and side effects. Reflection votes and acquired solutions each had paired effects on six integer grades across the selected cases. The local banks and finite retrieval state had no single-group grade effects here. CP102 learns these attributions from measured outcomes. It does not promote a repair automatically or establish how often these causes matter outside the selected cases.
