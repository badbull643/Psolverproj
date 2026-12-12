# Transfer review · IMO 2018 Day 1

The selection, [initial attempts](ATTEMPTS.md) and their local hashes precede solution consultation. This is manual model work. Training exposure cannot be excluded. There is no independent grading, clean holdout or matched estimate of improvement. [Official task paper](https://www.imo-official.org/problems/2018/eng.pdf) · [Official shortlist with solutions](https://www.imo-official.org/assets/documents/problems/2018/IMO2018SL.pdf)

## P1 · Projection

The common centre argument is complete on the nondegenerate statement. The signed normal components agree because the radii land on the specified exterior sides. The official geometric development also compares offsets of the perpendicular bisectors. The vector reflection is a short way of encoding the same equality. This is close to the conventional method. No evidence of an advantage for the multiple-answer framework.

## P2 · A sign requirement suffices

Both the initial proof and a published approach force the repeating sign pattern of one positive and two negatives. The key inference in the initial proof is that q, −a, p, −b would give ap>1>aq if p is positive and below one. The earlier positive q must be smaller still. A cycle rules this out. The explicit triple −1,−1,2 verifies sufficiency for multiples of three. Nothing about uniqueness of the real sequence is needed. This illustrates asking a weaker sufficient question.

## P3 · Sharing one scarce resource

Both the initial argument and the official solution find the saturated sum along the chain of larger children, forcing exactly one value from 1 through n in every row. The official solution uses a subtriangle avoiding the small entries and obtains stronger general restrictions. Our frozen proof instead charges the n highest entries to the positions of the small children and bounds the number of rows available to them. The count 1,136 versus 2,018 suffices. The computed bound is conservative.

For the proposed extension put h=max{j : j(j+1)/2<n}. The test excludes all n≥31. For h=7 and n≥31, 4h+2<n. For h≥8, h(h+1)/2≥4h+2, so again 4h+2<n. This implies 2h+floor((n+2)/2)<n. Direct substitution also excludes 27 and 28 but leaves 29 and 30 undecided. At n=4 the estimate allows the official example. This is an implication of the recorded argument, not an improvement over the published restriction.

## What transferred?

Projection, sign reduction and an aggregate resource constraint respectively. Only the third gives a clear instance where many local choices compete for a common resource. None of the three involved generating a scenario table and executing the V71 algorithm. Treat these as candidate proofs checked internally against a reference, with no competition score. Section 8 transfer next falls around V74–76.
