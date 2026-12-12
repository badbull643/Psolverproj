# V71 · IMO 2018 Day 1 · Initial attempts before solution consultation

These are manual model arguments on the [official statements](https://www.imo-official.org/problems/2018/eng.pdf). No scoring. Public exposure is possible, especially the familiar third problem. The preselected set is complete. No model comparison.

## P1 · Geometry

The goal of parallelism is equivalent to matching the heights of F and G in the direction of the internal bisector of A. The equal lengths AD, AE suggest projections, but the centre of the projections needs to be common. The circumcentre O is such a centre.

Let t=AD=AE. Let u,v be the unit vectors along AB and AC. The projection of F onto AB is the midpoint of BD, and that of O is the midpoint of AB. Thus OF as a vector has component t/2 along u. Likewise OG has component t/2 along v. Both vectors have length R. They lie on the exterior sides of their respective chords, since O lies inside the acute triangle and each chosen minor arc lies opposite the remaining vertex. More explicitly the outward normal component of each radius is the positive number √(R²−t²/4). Reflection in the line through O parallel to the internal angle bisector exchanges both unit directions and both outward normals. It takes F to G. Thus FG is perpendicular to that bisector, as is DE by the equal-length condition. The argument uses the nondegenerate reading of the named lines and bisectors. The projections extend by continuity wherever the lines are defined.

A direct comparison of AF and AG would not follow from the input. Matching signed projections and lengths suffices. This is standard geometry. The choice of arc removes the reflection ambiguity. No genuine multi-answer search was required.

## P2 · Periodic recurrence

Indices are cyclic. A zero forces the next two terms to be one, which leads to growth. Two successive positives have next term greater than one and give two successive terms greater than one, then a strictly increasing positive tail. Neither can occur. There is a positive term since two negatives force a positive.

Suppose a positive p is less than one. Its predecessor is negative by the preceding result. The two preceding terms have negative product. Thus the term two positions back is positive. To see that this earlier positive is itself below one, name the local segment q, −a, p, −b with a,b positive. From p=1−aq and −b=1−ap we have ap>1>aq. Hence 0<q<p. Repeating backwards gives an impossible strictly decreasing sequence among finitely many entries. A positive equal to one needs a zero in the preceding pair. Thus all positives exceed one.

Each positive consequently has two negatives immediately before it. A run of three negatives cannot occur. Hence there are exactly two negatives per gap, and n is divisible by three. Conversely the repeated triple −1,−1,2 satisfies each of the three recurrences, so all such n work. No uniqueness of periodic values is required.

The useful obligation is the permitted sign pattern, much weaker than solving for all real orbits. The sign argument and backwards descent do the mathematical work.

## P3 · Anti-Pascal array

Write n=2018, N=n(n+1)/2. Every entry appears once. Starting anywhere above the bottom, go to the larger child. It equals the current value plus the smaller child. From the top the final value is therefore the sum of the top and n−1 distinct off-path entries. The sum is at least N and at most N. Consequently the summands are exactly 1 through n, one in every row. Call these entries small.

Several attempted estimates were insufficient. A threshold of N/2 allows too many high entries in the lower rows, and tracking how other paths could coalesce with the main path was inconclusive. Instead choose the threshold dictated by the forced small entries. Call the n values strictly greater than N−n high.

Any high entry above the bottom needs a smaller child of value strictly less than n, since even the larger child cannot exceed N. Every row below has exactly one small entry. At most two high parents in any row can use that entry. Further, if h steps remain below a high entry, descending by larger children adds h distinct positive integers of sum less than n. Therefore h(h+1)/2<n, hence h≤63 since 63·64/2=2016 and 64·65/2=2080. This permits at most 126 high entries above the bottom.

Two adjacent high entries on the bottom give a difference less than n, a small entry in the preceding row. There can be at most one adjacent high pair. With b high positions in a line of length n, there are at least b−(n−b+1) adjacent high pairs. Thus b≤1010. The total is at most 1136, smaller than 2018. Contradiction.

Here local alternatives must share a scarce resource across a whole row. The needed information was what the maximal path forces about the location of all small values. This resembles the research question about joint compatibility, but the proof is a direct counting argument. No actual invocation of the tree engine.

## Extension proposed before consultation

For n≥2, let h be the largest integer with h(h+1)/2<n. There can be no such array when 2h+floor((n+2)/2)<n. This estimate is conservative. Check the range and compare with the published solution. Seek a counterexample to any claim that the same estimate rules out n=4, where the statement itself gives an array.
