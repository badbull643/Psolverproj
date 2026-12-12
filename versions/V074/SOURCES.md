# V74 · Targeted comparison with earlier work

12 December 2026. The proofs in this checkpoint are self-contained. Prior methods restrict what can reasonably be claimed.

- [dtControl, Decision Tree Learning Algorithms for Controller Representation](https://arxiv.org/abs/2002.04991). Multiple admissible actions and choosing a compatible action in a decision tree have prior applications. The benchmark here has a fixed query catalogue and an exact depth budget.
- [MurTree, Optimal Decision Trees via Dynamic Programming and Search](https://www.jmlr.org/papers/v23/20-520.html). Dynamic programming, bound propagation and search for small trees are established. The finite comparisons use our implementations, with a different objective from classification error. No head-to-head performance claim against MurTree or dtControl.
- [Algorithms for Implicit Hitting Set Problems](https://karthik.ise.illinois.edu/pubs/implicit-hitting-set.pdf). A selector which must hit an unknown family of obstructions is an established pattern. In our case the root simultaneously defines the two exclusion sets.
- [Parity decision tree and affine subspace background](https://people.eecs.berkeley.edu/~jswright/papers/paritykill.pdf). Parity paths and subspaces are standard. The threshold argument adds the requirement to use an allowed output and counts its full available support.
- [Geelen and Nelson, The critical number of dense triangle-free binary matroids](https://arxiv.org/abs/1406.2588) and [Evolution of random representable matroids, minors, circuits, connectivity and the critical number](https://www.sciencedirect.com/science/article/pii/S0095895626000444). The critical number generalises graph colouring. Section 5 of the proof note gives the elementary column-colouring proof and uses the established parameter explicitly.

Before suggesting publication, check prior work on relational parity decision trees, parity certificate complexity, incomplete Boolean functions and critical exponents. The exact family, upper and lower bounds and experiments are internal work. They have not received external review.
