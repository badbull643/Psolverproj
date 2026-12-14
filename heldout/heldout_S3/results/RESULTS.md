# Held-out S3 · results (engine V114, frozen; solver-only track; 600 s per problem; run one at a time)

| Problem | Official answer | Engine | Evidence | Time |
|---|---|---|---|---|
| L1 (HMMT Nov 2026 Guts 16: smallest multiple of 2026 whose divisors' divisor counts all divide it, answer N/2026) | 240 | **240** | exhaustive | 0.3 s |
| L2 (HMMT Nov 2026 Guts 26: 5×5 dots, two per row and column, a grid-aligned rectangle) | 5/17 | **5/17** | exhaustive | 21.8 s |

**Score: 2/2.**

## What this shows, and what it does not
- **Both problems were within reach of exact evaluation of the literal encodings.**
  - L1: the search over multiples stops at j = 240, and each check is small.
  - L2: listing the 3.3 million selections takes 22 s.
  - The scheduler gave direct evaluation the time, and the rest went to discovery.
- **The new witness machinery fired on L2** (the small cases 0, 1, 0, 1/5 were not described, an obligation was
  opened, and three constructions failed), **but it did not contribute to either answer.** The control arm recorded
  that it did not beat the plain route.
- **So this confirms that the frozen engine and the literal encodings are correct on fresh problems.** It is not a
  test of discovery. That needs problems beyond exhaustive evaluation at the stated size, where small cases, witnesses
  and constructions have to carry the answer.
