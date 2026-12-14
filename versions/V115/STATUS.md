# V115 · reasoning from the problem's own symbols (frozen, tag V115)

**14 December 2026 · Claude.** This follows Daniel's diagnosis of the S4 failure. The engine reasoned only from
data, and when no data could be computed, nothing else got going. His two ideas, both already in the notes, are:

1. **The necessary information is in the symbols** (the V15 note: a|b, b|c → a|c). The V15/V16 theory had turned
   into a data-only `implications()` step.
2. **Where there is no data, make the statement's parts the data.** The elementary operations act on any set,
   including the variables and conditions of the problem itself.

## What changed

New module `psolve/termops.py`. It handles an inner `exists S` over sets of integers from an unbounded range:

- **Read the body as parts.** The body splits into known members (`member(t, S)`), universal blocks
  (`forall a in S, forall b in S, …: phi`) and residual conditions.
- **Specialise.** Every substitution of a block's variables by a known member or by one of two fresh elements is
  applied to phi; setting two variables equal is one such substitution. Each result is a necessary condition, on
  every element (one fresh element), on every pair (two), or on the known members (none).
- **Bound.** The existing Bounder reads a limit off a single-element condition. This makes the inner search finite
  and exact.
- **Decide.**
  - A size count first: if fewer than k elements are allowed, the answer is no.
  - Otherwise CP-SAT runs with the pair exclusions, plus counterexample cuts from the original condition.
  - "No" is a proof, because every constraint is necessary.
  - "Yes" comes with a witness checked against the whole original condition.
- **Fallback:** when a step does not apply, the old search runs unchanged.
- **Reporting:** the run report lists what was derived ("Derived from the symbols: …") and labels the evidence
  accordingly.

## Results

**M1 (HMMT Nov 2026 Guts 23, now a development problem): 720, correct, about 73 s in the full engine.**
- **What it derived:**
  - Substituting a = x and b = c = n gives "x divides n²", a condition on every element alone. The declared
    divisibility bound turns it into a limit.
  - Setting variables equal gives conditions on pairs. With them, CP-SAT proves every n < 720 impossible.
  - The set it found was checked against the original condition.
- **Small cases** are now computable: 1, 2, 4, 6, 12, 12, 24, 60 for set sizes 1, 2, 3, 4, 5, 6, 8, 12.

**A made-up check with a different condition** (a ≤ b + c, where the limit comes from interval reasoning, not
divisibility): 24 for size 25, which is correct.

**20-problem regression at 60 s: 19/20**, the same as V114 (K1 is missed at 60 s, as before). The reduction fired on none of the 20; none has a search over unbounded sets. Results are in `runs/dev115`.

## NOT IMPLEMENTED / limits

- **Not self-application yet.** The operations are fixed code. They are not produced or chosen by the witness loop,
  and the obligation table does not see them. That is the §2d step.
- **Splitting by prime** (recoding an integer as its exponents) is not built. It was not needed here, but it would
  be needed to *describe* the answer, for example "the least n with at least k divisors".
- **Scope:**
  - Only `exists` over sets from an integer range with a lower end is reduced.
  - `forall` over sets, unbounded sequences, and conditions with no single-element limit are not.
  - The specialisations use at most two fresh elements.
- **Evidence for generality is thin:** one development problem (M1, designed with its solution in view) and one
  made-up check. It needs judging on unseen problems.
- **The scheduler still spent its first two direct runs (8 s, 45 s) without the answer.** The reduction runs inside
  evaluation, so the planner cannot predict it.
