# V60 follow-up after the planned results

The seven frozen comparisons and their negatives stand. Three additional checks investigate the unexpectedly large verification bill and the gap between 6.8125 and the six-reading bound on the simplex. These are retrospective analyses on the same matrices.

1. Solve for the exact minimum mean raw-only complete certificate cost and raw-only localisation cost separately by full decision-tree dynamic programming over sets of known coordinates. Check the decisions by independent traversal. Compare against pooled strategies on the same objective.
2. Construct a single joint plan by assigning each row its supplied index in binary. Partition coordinates by incidence in the requested parities, pair equal signatures, read leftovers individually. No optimiser over row permutations. Derive tight bounds on the entire simplex family, and test the general method on all matrices. Notify where it loses. Analyse arbitrary joint parity costs.
3. Compare restricted and recoded alphabets. Test an independently enumerated small non-linear case to fix the scope of the first-information result.
