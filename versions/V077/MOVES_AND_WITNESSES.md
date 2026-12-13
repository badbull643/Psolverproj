# V77 · Elementary moves and witness types (proposed update)

13 December 2026 · Proposal for Daniel to accept, amend or reject. Nothing earlier is superseded.

## Moves

The existing list (collect, compose, reverse, compare, combine, restrict, group, cancel, repeat, count, reify, name) is unchanged. V77 observed the following uses and proposes one addition.

| Move | V77 use |
|---|---|
| **group** | Orbit languages: identify points that a symmetry exchanges, and choose whole orbits. |
| **restrict** | Stabilizer descent: restrict to symmetries of the current best answer. Cut-back: restrict a modular set to a window. |
| **compare** | Compare the symmetry group of the constraints with that of the domain (the invariance gap). Compare a language's reachable sizes with a ceiling (the size witness). |
| **count** | Size witnesses: subset sums of orbit sizes. Divisibility (multiples of 7). |
| **reify** | Certificates: a dual solution becomes a stored, checkable object that closes every supergroup's language. |
| **quotient (proposed)** | Replace a domain by a quotient on which the constraint symmetry acts: Z → Z_M. Equivalent to *group* (identify integers with equal residue) followed by *cancel* (remove the boundary that broke the symmetry). The lifting lemma makes it safe for integer linear constraints. The cut-back is derived: preimage when the coefficient sum is non-zero, window otherwise. |

**The case for naming *quotient*.** It is the Galois-style move of passing to a structure where hidden symmetry acts. It recurred: Golomb rulers and sum-free sets in V77, and in the classical constructions (Singer, Bose–Chowla, Erdős–Turán). Its safety condition (lifting) and its cut-back rule are both general and checkable.

**The case against.** It can be expressed as group + cancel, and a shorter move list is easier to audit.

## Witness types

| Type | Says | Examples in V77 | Cost to compute |
|---|---|---|---|
| **Size obstruction** | No union of this language's orbits has a size in (incumbent, ceiling] | Coset sizes are multiples of 7 against a ceiling of 19; 41,287 k-wise languages closed | Subset-sum bit-set |
| **Forced-element obstruction** | Every candidate contains a bad element | Every order-9 subgroup contains 3g; its coordinates are never ±4 | One group computation |
| **Certified ceiling** | This language, and every larger group's, cannot beat k | Weighted θ′ language bounds; 284 exact certificates | A small SDP plus an integer check |
| **Stabilizer poverty** | The best answer has few symmetries, so symmetry languages will stall | Stabilizers of order 7 and 8 for the open odd-cycle cases | Backtracking over the symmetry family |
| **Mismatch (invariance gap)** | The constraints have a symmetry the problem lacks | Golomb, sum-free, 3-term progressions: translation and/or scaling broken by the interval | Empirical test of a few maps |

**The rule pattern that held throughout:** a witness names one property, and the next move changes only that property, keeping the incumbent.

**The rule pattern that failed once, and must be added:** after the move, compare with direct search in the original space at the same cost, and keep the winner (3-term progressions).
