# V66 · Targeted prior-work check

This is a scoping review for the change of model in V66. It supplements the V64 review. It establishes several reasons to avoid a novelty claim. It does not establish that the precise marginal bound or its finite-field qualification is new.

## What the data can determine

- [Van Waarde and colleagues, The informativity approach to data-driven analysis and control](https://arxiv.org/abs/2302.10488) study what can be concluded about systems consistent with data. V66 adopts this quantifier explicitly. The observation model here gives an entire image vector on demand.
- [Stevens and Coulson, Informativity for Data-driven Prediction](https://arxiv.org/abs/2604.11726) address prediction from recorded data with known inputs and give sufficient conditions. The question isolated here is the minimum number of fresh arbitrary input queries required for specified final states of a single unrestricted linear endomorphism. Prediction of a single functional deserves separate treatment.
- [Sun, Woodruff, Yang and Zhang, Querying a Matrix through Matrix-Vector Products](https://arxiv.org/abs/1906.05736) set matrix queries in a broader complexity programme. The property requested and allowed oracle access matter. V66 counts exact one-sided evaluations with trusted history. Its indistinguishable completions give no general runtime lower bound.

## What the algorithms inherit

- [Wiedemann, Solving Sparse Linear Equations Over Finite Fields](https://www.enseignement.polytechnique.fr/informatique/profs/Francois.Morain/Master1/Crypto/projects/Wiedemann86.pdf) uses linear recurrences from iterated matrix products. A scalar projection of an orbit can discard information. V66 retains and checks whole vectors.
- [Neunhöffer and Praeger, Computing Minimal Polynomials of Matrices](https://www.math.rwth-aachen.de/~Max.Neunhoeffer/Publications/pdf/minpoly.pdf) provide context for cyclic subspaces and annihilators. V66 finds a relation for a generator, which can be strictly smaller than the minimal polynomial of the operator.
- [Neiger, Pernet and Villard, Computing Krylov iterates in the time of matrix multiplication](https://arxiv.org/abs/2402.07345) study fast generation of Krylov data. [Bostan and Mori](https://specfun.inria.fr/bostan/BoMo20.pdf) provide context for fast distant terms of linear recurrences. V66 uses simple packed elimination and polynomial reduction. Faster implementations could change the crossover.
- [Soodhalter, de Sturler and Kilmer, A survey of subspace recycling iterative methods](https://onlinelibrary.wiley.com/doi/10.1002/gamm.202000016) discuss reusing subspaces in related linear systems. The general principle of retaining a useful subspace has ample precedent. V66 records the exact action of one power on a certified domain in finite arithmetic.

## Remaining review obligation

Before claiming priority, search specifically for exact data-dependent query complexity of powering with partial linear maps, completion-invariant scalar outputs over small fields, and online reuse of restricted matrix functions. Compare theorem hypotheses and conclusions line by line. The work so far supports an internal proof and an experiment within an established framework. None of these sources certifies the V66 conclusions.
