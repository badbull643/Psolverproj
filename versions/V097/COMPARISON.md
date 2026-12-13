# V97 · Comparison with the official solutions (written after the attempts were frozen)

**Frozen attempts:** `ATTEMPTS_FROZEN.md`, SHA-256 ffd75690…f07, fingerprinted at 17:55:50 UTC. The official solutions (egmo.org/egmos/egmo15/solutions.pdf) were opened afterwards. They are summarised in my own words below and not reproduced.

**No official score is assigned** (strategy guide §8: no independent adjudication). The assessment below is my own and not independent.

| problem | official answer | my frozen attempt | assessment |
|---|---|---|---|
| P1 | M = 1013² | M = 1013², with a complete proof | **Correct answer and construction.** The lower-bound proof takes a different route (comparing rows of prefix parities, then pigeonhole) from the official one (four rectangles anchored at a corner, cell by cell). It looks complete to me; this needs independent checking. |
| P2(a) | bounded, B = n! | bounded, B = lcm(1..n) | **Correct.** A different but equally valid bound. |
| P2(b) | 2026 divides f(n) for n ≥ 1024² (one official solution) | not solved | **Missed the key idea** (details below). |
| P3 | f = 0, x, −x | same answers; partial proof with 2 gaps | **Right answers; incomplete proof.** The route matched the official structure as far as it went. |

## What was missing, in terms of the project's operations

**P2(b): the boundary case of a witness I already had.** I had the right witness: the maximum f(n) admits no move that increases it, so f mod j < j/2 for every j. I did not "push it to the boundary":
- **The tie-breaking rule is where the content is.** If 2^ℓ exactly divides f(n), then f(n) mod 2^{ℓ+1} is exactly half of 2^{ℓ+1}. Halves round up, so the move j = 2^{ℓ+1} would increase f(n). Hence high powers of 2 must divide f(n).
- **The odd factor comes from a family of moduli.** It follows from remainders modulo 2^j·1013, compared across the whole family. This only takes effect for very large n (n ≥ 1024² in one solution).
- **Computation could not reveal it:** my exact data went up to n = 31.

The operations this calls for, both elementary but not applied:
- **compare** at the tie or boundary case;
- **repeat:** apply the witness across a scaled family of moves, not one move at a time.

**P3: a transform that gives sign information.** I reached injectivity, oddness and |f(x+y)| = |f(x) + f(y)|. Two steps were missing:
- **f(0) = 0:** the official solution gets it by chasing zeros of f through the equation.
- **The finish:** substituting squares, f(x²) = f(x)², shows f is nonnegative on positive inputs, and an additive function that is nonnegative there is linear.

Again elementary operations, unused at the right moment:
- **transform:** substitute x² for x;
- **compare:** use sign information.

## What this says about the framework (honest reading)

- **On P1 the project's toolkit worked fully:** representation by prefix parities, comparing rows, and pigeonhole.
- **On P2 and P3 the toolkit contained the needed operations, but selecting them at the right place failed.** This is the same finding as in the engines. Having all operations available is not enough; the decisive part is the witness that points to which operation to apply, and where.
- **The new lesson: push a witness to its boundary case.** On P2 the witness was right but was not taken to its extreme case (the tie). That is a concrete rule worth adding to the selection policy.
- **Caveats:**
  - exposure to these problems before the attempt cannot be ruled out, and the attempts were written by the same model that runs the framework;
  - nothing here shows the framework improves problem solving over a conventional approach. That would need the matched weaker-model protocol of §9.
