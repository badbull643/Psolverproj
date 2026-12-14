# Held-out S2 · results (engine V110, frozen; solver-only track; 600 s per problem; run one at a time)

| Problem | Official answer | Engine | Evidence | Time used |
|---|---|---|---|---|
| K1 (General 7: rectangle partitions of the 11×11 grid minus even-even cells) | 3^4 · 5^16 · 7^16 | none | none | 146 s of 600 |
| K2 (Theme 2: least nonzero d + s, with 102 dividing d, 103 dividing s, 100 dividing d + s) | 3500 | none | none | 600 s |
| K3 (Theme 7: soldiers pointing, exactly 3 mutual pairs) | 63/128 | **63/128** | exhaustive | 0.1 s |

**Score: 1/3.** The easy one was solved by plain listing.

## Which new V110 features triggered
- **Necessary information:**
  - K1: it ran, and reported a certificate of insufficiency (no summary sufficient at size 2);
  - K2: it found no small case with more than one answer.
- **Curriculum:** it ran on K2 (3 variants), and named nothing.
- **Did not trigger:** reformulation, two-constant tables, conjectures, template transport. The runs never produced the
  material they work on: enough small cases, named summaries, or named sequences.

## Why the two failures happened (diagnosed after the run; the engine was not changed)
**K1.**
- Direct evaluation at size 11 cannot list subsets of the rectangles.
- The small-case sweep got sizes 0, 1 and 2 (values 1, 1, 3). Size 3 (value 81) takes about 7 s, over the fixed 3 s
  cap per small case, so the sweep stopped with 3 terms, under the minimum of 4, and nothing was described.
- The full-size stage had nothing to do for a count with a covering condition.
- **The run then ended at 146 s, leaving 454 s unused.** No stage takes up time left over by others.

**K2.**
- This is a minimum over pairs of unbounded integers, with no inner quantifier, so the interleaved search of V108 does
  not apply.
- Listing pairs in diagonal order finds valid pairs, but it can never prove a smaller sum impossible, and the
  ordering-by-score of V106 applies only to inner maxima and minima over finite domains.
- Listing pairs in order of increasing score (the sum) would make the first valid pair the exact answer, about 6
  million checks.

## Engineering gaps exposed (candidates for V111, general, not specific to these problems)
1. **Leftover budget is not reused.** When stages end early, give the time back: retry the small cases with a larger
   cap per case, then rerun the discovery stages.
2. **The 3 s cap per small case is fixed.** It should grow when the sweep is short of terms and time remains.
3. **Ordering by score for the outer search:** for a minimum over an unbounded domain whose score cannot decrease as
   coordinates grow, list objects by increasing score and stop at the first valid one (exact, with that property
   checked).
4. **K1 needs a structural idea** (the answer is a product of local factors). Even with more small cases, a sequence
   description alone is unlikely to find it. This is a test for reformulation and necessary information, once they
   get the small cases they need.
