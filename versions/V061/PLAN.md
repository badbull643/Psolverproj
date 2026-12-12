# V61 · 12 December 2026 · Design before data and results

## Question

Can we learn which combinations of binary observations reduce the expected cost of producing a verified witness, with only random examples? What changes if the objective is first evidence, predictive information or estimated total work? A win over greedy questioning alone is insufficient. Compare against conventional exhaustive subsets and optimal depth-limited decision trees. No Qwen or human trial.

## Contract

Eight disjoint rows of length c_i, all even except one odd. A witness must expose every original bit of the odd row. Conditional on its position, rows are independent uniform strings of the prescribed parity, independent of the clues. Open one row at a time for c_i bit readings. Even if only one remains, it must be opened. Before opening any rows, one may adaptively buy up to three of 12 unit-cost binary clues. No interleaving. The engine sees the row costs and independent labelled examples (12 bits, odd index), never the group, the generator or the full distribution. Policies specify an adaptive question tree, a predicted probability vector and a complete row order per leaf. Every arm must actually verify the witness. A no-clue policy ranks by empirical prior divided by cost. It always counts as an option for the held-out selection.

## Worlds

Generate 10 independent fair bits. Append the complement of bit 8 (zero based) and the AND of bits 6 through 9. Independently shuffle and optionally negate displayed clue columns and permute row names each replicate. Default costs four. Default conditional law is 7/8 uniform on a specified nonempty subset plus 1/8 uniform on all eight. Use integer weights with denominator 64. Eight preselected families, equally weighted.

- braid: high bit of row index is XOR of bits 0,1,2.
- fork: bit 0 selects a pair (1,2) or (3,4). The index is the selector followed by the two selected bits.
- votes: high bit is XOR of majority on bits 0..2 and majority on 3..5. All row costs eight.
- triangle: high bit is existence of a triangle on four vertices with edges given in lexicographic order by bits 0..5.
- mixed: the index is the XOR of bits 0 and 1 followed by bits 2 and 3. First four rows cost two, last four cost ten.
- ordered: weights 15,13,11,9,7,5,3,1. According to bit 0 transfer one unit from first to last or vice versa. Information is possible but optimal order never strictly reverses.
- rare: uniform except when bits 4..9 are all 1. Then use the default mixture for high bit equal to bit 0.
- null: independent uniform target.

Twelve independently generated encodings and sample draws per family. Fit on n=128 and 1024 examples, select a depth or candidate on n/2 separate examples and confirm one final proposal on a further n/2 examples. Disjoint independent streams, smaller samples prefixes within stage. Seeds anchored at 610000. IID sampling with replacement, repeated values allowed. Do not treat repeated encodings as independent families. Freeze plans, code, data and policy choices before evaluating full laws. Full laws only for simulation and final scoring. No tuning on test outcomes.

## Methods

Use empirical leaf counts with one pseudocount per row for forecasts and ordering, ties by displayed index. Candidate construction on fit examples alone. Include no clues, strongest association at earliest empirical contrast (maximum single-column information gain when possible), exhaustive fixed subsets of sizes 1..3 by entropy or by raw proof cost, greedy information trees, globally optimised entropy trees, globally optimised trees for total empirical proof cost with stopping, and an ablation fitting row ranks on half and scoring splits on the other half. Exhaustive fixed and entropy tree arms consider each depth, including 0, and choose by validation mean total cost. Greedy trees use the same depth selection. Remove empty-child splits in adaptive planning. Use empirical entropy in bits, rounded for objective ties. Proof trees use unsmoothed empirical cost evaluated on the proposed ordering. For split-sample trees keep the half-fit orders. Test a portfolio choosing among all candidates by validation cost, ties preferring no questions, then earlier candidates. Record every model including failures. Shared statistics and at most depth three for every arm. Log transition and candidate counts, training and scoring time, example acquisition costs. Make no equal CPU claim.

## Guard and evaluation

Protect the portfolio by independent confirmation against no clues. For paired savings D and B = sum of row costs + 3, use an equal mixture of products of (1+tD/B) for t=1/8,1/4,1/2,3/4,1. Release when the mean product is at least 20, else use no clues. This is a per-selected-policy 5% test under the no-positive-mean null, with no global familywise claim. Separately record the unprotected portfolio.

Primary measure is exact expected total paid readings on the full distribution at n=1024, averaged equally across replicates and families. Primary comparison is the protected portfolio against the validation-selected globally optimised entropy tree, strongest other arms also reported. Secondary measures include n=128, per-family means, paired changes, clue cost, proof cost, probability quality (multiclass Brier and total variation to true conditional leaf probabilities), calibration, selection optimism, false releases and misses relative to the no-clue comparator. Report full-law optimal three-clue cost, test every reachable transcript against real raw certificates on representative rows and prove why other row orientations have identical costs. Record amortisation with a stated label price. A tie or regression versus simpler methods counts against a broad advantage. Keep V60 negatives and inherited open questions. Follow-ups on the same tasks are exploratory.
