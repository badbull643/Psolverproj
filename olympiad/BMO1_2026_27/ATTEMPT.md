# BMO1 2026 (taken 18 Nov 2026), Problem 1 · frozen attempt

Chosen by rule before reading: Problem 1. Paper postdates the model's training cutoff (June 2026). No solution opened before this file was hashed.

Problem (paraphrased): colour 1..26 red/blue, at least two red; snug if max(red) - min(red) = number of reds. Count snug colourings.

Engine pipeline output (run on the linked computer):
- restrict: counts for n = 2..14: 0,1,4,10,20,35,56,84,120,165,220,286,364
- name: lowest-degree polynomial is cubic (held-out n=10..14 pass); library match C(n,3)
- quotient/witness: (min, max, gaps inside range) is the smallest injective feature set; every snug set has exactly one gap; (min, gap, max) hits every 3-subset exactly once (n=12)

Answer: 2600 = C(26,3).

Proof. Let R be the red set, a = min R, b = max R, k = |R| >= 2, so b - a = k.
R lies in {a, ..., b}, which has b - a + 1 = k + 1 elements and contains a and b.
So exactly one number m of {a, ..., b} is not red, and m != a, b, so a < m < b.
Map R -> {a, m, b}, a 3-subset of {1..26}.
Inverse: given a < m < b, take R = {a, ..., b} \ {m}. Then |R| = b - a, min R = a, max R = b
(since m is neither end), |R| >= 2, so R is snug, and it maps back to {a, m, b}.
The two maps are inverse, so snug colourings correspond to 3-subsets of {1..26}: C(26,3) = 2600.
(Blue is everything else; numbers outside [a, b] must be blue, so R determines the colouring.)
