# V104 · everything built in by hand (charter §2c)

Written by Claude. Each entry was chosen by Claude, not constructed by the engine. The aim of later versions is to
shrink this list: derive these items from a minimal core and the engine's own failures.

## Core (arguably necessary)
- **The problem format:** `PARAMS`, `KIND` (count / max / min / exists / all / sum / value), `OBJECTS`, `ok`, `score`, `value`.
- **Typed object constructors:** integers, subsets, sequences, tuples, permutations, functions / colourings, cells / points.
- **Evaluation:** enumerate a space and check the condition, in time-capped worker processes.
- **Exact rational arithmetic and linear algebra** (Gaussian elimination, null spaces), and the CP-SAT solver as an external tool.

## Built in but not necessary (targets for derivation)

**Description families** (`describe.py`):
- polynomials of degree up to 6;
- linear recurrences with a constant term, of order up to 4;
- quasi-polynomials of period 2–4 and degree up to 2;
- hypergeometric terms with a quadratic ratio.

**Yes/no predicates** (`describe.py`):
- always, never;
- prime, power of 2, perfect square, odd, even;
- n mod m in a set, for m from 3 to 12;
- thresholds n ≥ t and n < t.

**Transforms for building** (`build.py`):
- differences, ratios, partial sums;
- dropping the first 1 or 2 terms;
- dividing by n!, 2^n, 3^n, C(2n, n) or n;
- subtracting a library sequence;
- compositions of at most 2.

**Witness → transform priorities** (`build.py`):
- ratios growing → divide by n!, then ratios, then divide by C(2n, n);
- ratios settling → ratios, then divide by 2^n or 3^n.

**Features for yes/no building** (`build.py`):
- number of prime factors, with and without multiplicity;
- largest and smallest prime factor;
- number of divisors;
- exponents of 2 and of 3;
- digit sum;
- n, and n mod m for m from 2 to 12;
- atoms "= c", "≤ c" and "≥ c", joined in pairs by "and" or "or".

**Full-size operations** (`structure.py`):
- local search moves per type: add, remove or swap elements (subsets), change one entry (sequences, tuples, functions), swap two entries (permutations);
- 12 moves per step, 2000 steps per restart, 30% acceptance of equal moves;
- probing for minimal forbidden sets up to size 4;
- the monotonicity test with 60 samples;
- the explanation check with 400 random and 20 greedy samples;
- the learning loop: up to 40 constraints per failed candidate; the first round limited to 0.5 s, doubling.

**Settings** (`run.py`):
- stage order: full size first for optimisation over subsets, small cases first otherwise;
- time shares: direct evaluation 20%, the first stage up to 60–75%, the second up to 95–97%; inside the full-size stage, 15% / 20% / 45% / 50% / 92%;
- small cases: up to 3 s each, stopping after 2 time-outs, with "small" meaning at most 3 for the other constants;
- the evidence ranking: exhaustive > exact-structure > pattern > search > partial;
- a description must be checked on at least 2 terms it was not fitted to, and the build step holds out 2;
- the library stores 40 terms of each built sequence.

**The Qwen harness** (`harness/`):
- the prompts;
- the format guide;
- three example encodings (O03, O11, C05);
- the number of samples, tries and repair rounds;
- the 60% solver share;
- the answer extraction rules.
