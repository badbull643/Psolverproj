# V98 · Certified elimination, and the framework applied to its own operations

**13 December 2026 · design frozen before any run (`code/laws_v98.py`). Domain: law discovery.**

## Where the idea comes from (the uploaded V76 save point)

- **The V65 direction:** a failure has a witness, and the witness "states what a stronger operation must rule out".
- **The V76 interval theorem:** groups that a failed attempt cannot separate certify that whole intervals of operations cannot work, so they are excluded without being tried. The theorem also stresses that ties matter.
- **V57/V58:** "can a learner discover which structural law to test from the operations themselves?"

V98 put these back into the engine:
1. **Certified failures rule out families of formula shapes.**
   - an irrelevant group is dropped;
   - a non-separable result eliminates every product and sum shape, and names the missing operation;
   - a sign change, or a non-monotone result, eliminates the shapes that provably cannot do that.
2. **Uncertified failures never eliminate.** They queue more effort instead.
3. **Self-application:** before any law, the engine tests which shapes contain which, and drops the redundant ones.
4. **A new access model, recorded as such:** extra measurements inside the training range ("oracle"). A data-only arm is run alongside.

## Results (30 s per law; extrapolation scoring as in V96b)

| set | V96 engine | V98 (oracle) | V98 (data only) |
|---|---|---|---|
| holdout: 20 fresh random Feynman laws | 9 | 9 | 9 |
| development: 32 laws already seen (V96 + V96b) | 20 (V96 + V96b runs) | **21** | 21 |

- **All 30 recovered formulas are exact.** `replay.py` re-checks each on new extrapolation points, using the standard library only.
- **Three rows are missing:** one law each in V96-holdout, V98-data-only-holdout and V98-data-only-development. Their background processes stopped when the launching cell ended. In each case V98 with the oracle had also failed that law, so they are counted as unrecovered.

**No gain in laws recovered on the holdout.** The development gain is one law (ω₀/(1 − v/c)), found because dropping the irrelevant variable left fewer shapes to try.

## What did change: how the engine fails

| V98 (oracle) failures | development | holdout |
|---|---|---|
| **certified, missing operation named** | 4 | 3 |
| uncertified (out of time) | 7 | 8 |

- **The certified failures use zero fitting attempts.** Examples:
  - **velocity addition:** a certificate proves it is not a product or sum of separate parts;
  - **arcsin(λ/(nd)) and arccos(…):** the same certificate, naming the missing operation correctly. These laws need two groups merged into one ratio before a function applies.
- **The V96 engine spent its whole time budget on these laws and reported nothing.**
- **The certificates issued:**
  - 26 irrelevant-group certificates (the distractor variable, every time it formed its own group);
  - 7 non-separability certificates;
  - sign-change and non-monotonicity certificates.
- **Cost of the extra access:** about 800 measurements per set.

**Self-application (operations as objects):** within its 4-minute cap, the engine found one true law of its operations, that u^a · u^b is the same family as u^c, and dropped the redundant shape. It ran out of time before testing the rest. This step worked but was small.

## Why the uncertified failures were not rescued

- **Escalation never ran in the frozen design.** The first pass used the whole budget (0 escalations).
- **An exploratory variant (first pass capped at half the budget, run only on the uncertified failures) let escalation run.** It made up to 7 extra fits per law but recovered nothing.
- **Doppler,** which needs 64 starts on one particular shape, was not rescued: that shape did not rank high enough to be escalated in time.

So the limit is again **selection: which uncertified shape deserves the extra effort**. The certificates eliminate well; they do not yet rank what is left.

## What this says

1. **The V76 idea transfers to law discovery.** Certified failures cleanly separate "the operation set cannot do this" from "the search did not find it". When it is the first, the certificate names the missing operation, at no fitting cost. That is the thesis of the V65 direction, now working in a domain outside the one where it was formulated.
2. **Certification is not recovery.** Without new operations the same laws stay unsolved. The certificates say which operations to add:
   - merging groups into one combined variable;
   - inverse functions;
   - differences of variables.
3. **Applying the framework to itself worked in principle but small:** one law of the operations was found. Ranking the survivors (V82-style selection) was not built, and the Doppler failure shows it is needed.

## Deviations, logged

- **The exploratory schedule variant** was added after seeing the results.
- **Three rows are missing** because their processes stopped (see above).
- **The development set is exposed:** its failures were known before V98 was designed.

## Files

- `code/laws_v98.py`, plus the V96 and V96b modules.
- `data/`: the PMLB metadata files.
- `results/`: every arm, the operation laws, and the recovered formulas.
- `python replay.py` uses the standard library only.
