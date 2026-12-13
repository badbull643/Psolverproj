# V97 · Olympiad transfer test: frozen attempts (EGMO 2026, Day 1)

**Frozen 13 December 2026, before opening any solution, marking scheme or discussion.**

## Protocol

- **The paper:** EGMO 2026 Day 1 (11 April 2026), all three problems, in order, with no replacements. Chosen as a different contest source from the recent IMO tests (strategy guide §8).
- **Statements:** read only from the official paper (egmo.org/egmos/egmo15/paper-day1-English.pdf), through a text extractor. They are paraphrased below and are not reproduced.
- **Problem 3's equation is uncertain:** the extractor lost a superscript. I read the equation as f((f(x)+f(y))²) = (x+y) f(x+y); this needs checking against the paper.
- **Exposure:** the paper predates my training cutoff, so I may have seen discussion of it. That cannot be ruled out. No blindness is claimed.
- **Solver:** the model itself, using the project's elementary operations and exact computation on small cases, with the computation labelled. This is not an independent or weaker-model evaluation (§9). Nothing is graded by an independent marker.

## Problem 1 · Board with an odd rectangle (my summary)

A 2026 × 2026 board has at least one red cell. Find the largest M such that some rectangle of at least M cells always contains an odd number of red cells.

**Answer: M = 1013² = 1,026,169.** Write n = 2026 and m = n/2.

**Representation (transform).** Let S(i, j), for 0 ≤ i, j ≤ n, be the parity of the red cells in rows 1..i and columns 1..j. Then S(0, ·) = S(·, 0) = 0. The board can be read back from S, so S is not all zero. The rectangle with rows (a, b] and columns (c, d] contains an odd number of red cells exactly when S(b,d) + S(a,d) + S(b,c) + S(a,c) is odd.

**Lower bound (separate, compare, count).** Let row vector r_i = (S(i,0), …, S(i,n)), so r_0 = 0.
- *Step 1: some far-apart rows differ.* Suppose r_a = r_b whenever |a − b| ≥ m. Then r_0 = r_n. If a, b ≤ m, both are at least m from n, so r_a = r_n = r_b. If a, b ≥ m, both equal r_0 the same way. If a < m < b, then r_a = r_n = r_0 = r_b. So every row equals r_0 = 0 and S ≡ 0, a contradiction. Hence there are rows a < b with b − a ≥ m and r_a ≠ r_b.
- *Step 2: the difference changes across a long gap.* Let w = r_a + r_b (mod 2). It is nonzero and w(0) = 0.
  - If w(n) = 1, take columns (0, n].
  - Otherwise pick k with w(k) = 1, and take (0, k] or (k, n], whichever is longer (at least m).
  - Either way there are columns c < d with d − c ≥ m and w(c) ≠ w(d).
- *Step 3:* the rectangle (a, b] × (c, d] is odd and has area at least m · m.

**Construction (group: the centre point).** Colour the 2 × 2 block of cells around the centre point (m, m) red. This is exactly the board with S = 1 only at (m, m). A rectangle is then odd if and only if (m, m) is one of its corners. So it lies in one quadrant and has area at most m².

**Check (computation, labelled):** an exhaustive search gives a minimum of 1 for n = 2 and 4 for n = 4, both equal to (n/2)².

**Status:** complete candidate proof.

**Operations that helped:**
- transform: prefix parity, which turns the board into corner sums;
- separate: rows as vectors;
- compare: pairs of rows;
- count: the pigeonhole step;
- group: the centre-point construction.

**The witness that drove it:** "all far-apart rows equal" forces S ≡ 0.

## Problem 2 · Rounding to multiples (my summary)

Start at V = 1. A move picks j with 1 ≤ j ≤ n and replaces V by the multiple of j nearest to V (halves round up). (a) Show the number is bounded. (b) Let f(n) be the largest reachable number; show that 2026 divides f(n) for all n beyond some N.

**(a) Complete.** Let L = lcm(1, …, n). Claim: V ≤ L always.
- A move from V lands on a multiple of j at most V + j/2.
- Suppose V ≤ L and the move lands above L. L is itself a multiple of j, so the landing value is at least L + j > V + j/2. Contradiction.
- Since 1 ≤ L, the bound B = L works.

**(b) Not solved.** What I have:
1. **f(n) is a fixed point of increasing moves:** f(n) mod j < j/2 for every j ≤ n. Otherwise some move would exceed the maximum.
2. **f(n) is a multiple of the last j used to reach it.**
3. **Exact small values** (computation, labelled), f(2..31):

   2, 4, 4, 12, 12, 36, 72, 72, 72, 192, 192, 1080, 1080, 1080, 3360, 27120, 28800, 65520 (n = 19–22), 306000 (n = 23–27), 388080 (n = 28–30), 3109680 (n = 31).

4. **What the data show:**
   - f(n) is far below lcm(1, …, n);
   - it has irregular large prime factors (113, 617);
   - divisibility by 2p for small primes p comes and goes as n grows.

   I found no mechanism forcing 1013 | f(n). Gap: the key idea for (b) is missing.

**Status:** (a) complete; (b) open.

## Problem 3 · Functional equation (my summary, equation as read)

Find all f: ℝ → ℝ with f((f(x)+f(y))²) = (x+y) f(x+y) for all real x, y.

**Candidate answers:** f ≡ 0, f(x) = x and f(x) = −x. All three satisfy the equation (direct check).

**Partial proof.** Write c = f(0) and h(y) = y·f(y).
- With y = 0: f((f(x)+c)²) = h(x). With x = y = 0: f(4c²) = 0.
- **Case c = 0:**
  - (A) f(f(y)²) = h(y).
  - **Injective on nonzero values:** if f(y₁) = f(y₂) ≠ 0, then (A) gives y₁ = y₂. If f(y₁) = −f(y₂) ≠ 0, then y₁ = −y₂.
  - **Zeros:** let Z be the zero set. For z ∈ Z, comparing (A) with the equation at x = z gives h(y + z) = h(y), so h is z-periodic. If f is not identically zero and Z contains some z ≠ 0, then every a with f(a) ≠ 0 must equal −z/2. That forces f to be nonzero at a single point, which the equation at x = y = 1/2 rules out. So Z = {0} or f ≡ 0.
  - **Oddness:** the equation at y = −x with Z = {0} gives f(−x) = −f(x).
  - **For x + y ≠ 0,** injectivity gives |f(x + y)| = |f(x) + f(y)|. Also (A) at y = 1 gives f(1)² = 1.
  - **Gap:** I have not shown from these that f is linear. A standard result that |f(x+y)| = |f(x)+f(y)| implies additivity would then give f(x) = kx, and (A) forces k = ±1. That step is not written.
- **Case c ≠ 0:** not resolved. I only derived f(4c²) = f(c²) = 0.

**Status:** answer conjectured; proof incomplete (two gaps).

## Summary before checking

| problem | status |
|---|---|
| P1 | complete candidate proof, answer 1013² |
| P2 | (a) complete; (b) open |
| P3 | answer conjectured (0, x, −x); partial proof with two gaps |
