# Held-out S1 · results (engine V107, frozen; solver-only track; 600 s per problem; run one at a time)

| Problem | Official answer | Engine | Evidence | Time |
|---|---|---|---|---|
| H1 (HMMT Nov 2026 Team 4) | 64 | none | none | 600 s |
| H2 (HMMT Nov 2026 Team 6) | 35 | none | none | 600 s |
| H3 (HMMT Nov 2026 Team 7) | 247 | **247** | exhaustive | 0.1 s |

**Score: 1/3.** The engine solved only the easy one, by plain listing (8! permutations).

## Why the two hard ones failed (read after the run; the engine was not changed)

**H1.** The question is "count n < 2026 such that some k has F_k = n", with k unbounded.
- For any n that never appears, the inner search over k never ends. Direct evaluation stalled, so the full-size stage
  had nothing to work on.
- The small cases (limit 0..6 gives 0, 0, 1, 2, 3, 4, 5) are trivial: every small value appears. They carry no
  information about which values are missed near 2026.
- What was missing:
  - a way to stop an unbounded "exists" when the sequence is non-decreasing (once F_k > n, no later term can equal n);
  - an insight into the structure of the values the sequence takes.

**H2.** The question is "least b > 1 such that some a > 1 has a² dividing a + b²", with a unbounded.
- For b = 2 no a exists, so the inner search never ends, and evaluation never got past b = 2.
- What was missing: bound propagation through divisibility. If a² divides a + b², which is positive, then
  a² ≤ a + b², which bounds a by about b. V106's interval reasoning reads only `=`, `<=` and `<`, not `%`.
  With that rule, the search becomes finite for each b, and listing b = 2, 3, ... would reach 35.

## What this says
- **Both failures have the same shape:** an unbounded existential inside a count or a minimum, where the condition
  implies a bound but not through a plain comparison.
- **Candidate general operations for V108:**
  - divisibility gives a size bound (`X % M == 0` and `X > 0` imply `|M| <= X`);
  - a monotone sequence stops an existential search (sample-checked, labelled as such).
- **Not shown:** none of the V105–V107 naming or abstraction machinery fired, because the engine never got far enough
  to have failures or witnesses to name.
