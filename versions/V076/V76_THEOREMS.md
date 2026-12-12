# V76 · What must the next operation do?

Internal mathematical note · 12 December 2026 · [Report](V76_RESEARCH_REPORT.md) · [Context](SOURCES.md)

## 1 · The obligation of a first question

Let X be a finite nonempty set of input rows. Each row x permits a nonempty set of answers A(x). Let G be the family of groups on which the remaining solver can finish. Say that fewer obligations cannot hurt, meaning that a subset of any member of G is in G. Assume the empty set is in G. In V76, a remaining solver can give one constant or ask one threshold question about one original input coordinate, with one constant answer per branch. The exact statements below hold for any such downward-closed family. A requirement to use every label or balance the branch sizes may violate this assumption.

A bad group W is any subset outside G. If the current language fails on X, choose a scalar function f and ask whether f(x)≤t. Both children are solvable exactly when the split separates every bad group. Indeed an unsplit bad group makes the containing child fail, and any failed child is itself such a group. Minimal bad groups suffice by finiteness.

**The interval theorem.** Each bad group supplies the constraint
$$ \min_W f\le t<\max_W f. $$
Thus all permissible thresholds form exactly the half-open interval
$$ [\,\max_{W\notin G}\min_W f,\quad \min_{W\notin G}\max_W f\,). $$
If X itself is solvable there are no bad groups and every threshold is harmless. An empty interval has a certificate consisting of at most two bad groups W,Z such that
$$ \max_W f\le \min_Z f. $$
For t at least the left quantity W stays in the low branch. For every smaller t, Z stays in the high branch. One constant bad group can serve both roles. Equality matters because tied values must travel together. This is a one-dimensional interval intersection argument.

Equivalently, the necessary comparison for a candidate operation g to survive this particular failure is
$$ \max_W g>\min_Z g. $$
There must be some pair of inputs across W,Z whose order reverses strictly, including breaking a tie. The winning pair need not be supplied. A reversal alone is not sufficient. All unresolved obstructions still matter.

**Why one shared cutoff matters.** On five rows with alternating labels 0,1,0,1,0, let the child ask one threshold on the row number. Each child works separately for some thresholds, but the first three and last three rows are bad. Their extremes coincide at row 3. No threshold works. Taking the remainder modulo two instead solves it immediately.

## 2 · Extracting and reusing a finite witness

A child question with two proposed answer labels i,j is impossible if any row allows neither. Otherwise each row permitting just one of them restricts the oriented questions usable by the child. Include both orientations of each raw threshold and both constant tests. Intersect the permitted test masks. The pair is possible exactly when the intersection is nonempty. Rows allowing both impose no constraint.

Keep only rows shrinking this intersection. An empty final mask gives a certificate of failure for that pair. Take the union over all failed pairs. A single row suffices for a pair rejected by coverage. The union cannot be solved by any allowed child, since a solution uses at most two distinct labels. With m≥2 answers and s nonconstant child tests, this construction needs at most the smaller of |X| and (2s+2) times the number of unordered pairs. The bound need not be small. For m=1 and nonempty allowed sets the task is constant.

The learned record is valid under a change of root operation because the child language stays fixed. If the child language grows, it must be checked again. This is why the experiment distinguishes where the new operation may be used.

On a sorted feature the low child's feasibility decreases as t rises, while the high child's increases. Binary search may discard all thresholds at least the current one after low failure, or all thresholds at most the current one after high failure. Retaining the actual bad groups further contracts the interval, possibly across other features. Computing the new feature on their rows first is exact. If their projected intervals have empty intersection no unseen feature values on other rows can rescue this operation. This saves candidate evaluations even when all original data have already been acquired.

## 3 · Constructing numerical coefficients from the failure

On the complete positive integer square of side n consider a first question of the form
$$ x+r y\le t . $$
This suffices for all linear threshold splits on the finite square, allowing the two children to swap. Negating a score reverses a nontrivial cut with a corresponding threshold change at the adjacent observed value. A split using only y can be realised by a sufficiently large slope. A cut at a tied direction can be retained under a sufficiently small perturbation because a valid nonempty split has a strict gap between its groups. Therefore it suffices to test open intervals of slopes. A constant solution is checked first.

**Intervals ruled out by one failure.** For a slope with no viable cut, obtain bad W,Z as in §1. Every slope s satisfying all the following inequalities must fail by the same row sets.
$$ x_i+s y_i\le x_j+s y_j \quad(i\in W,\ j\in Z). $$
These define a closed interval, possibly unbounded, containing the tried slope. Its right endpoint is
$$ b=\min_{i\in W,\ j\in Z,\ y_i>y_j}\frac{x_j-x_i}{y_i-y_j}, $$
with the minimum of the empty set interpreted as positive infinity. Thus the failed groups specify the next boundary to cross. There is no search over arbitrary coefficient magnitudes.

**Producing both groups.** Sort a strictly ordered score on N rows. The empty prefix is feasible, the full prefix is infeasible if the initial child solver failed. Likewise the full suffix is infeasible and the empty suffix feasible. Maintain l<r with the suffix after l bad and the prefix of length r bad. Initially l=0,r=N. At a midpoint cut, if the prefix is bad replace r, retaining a bad subset W. If the prefix works and the suffix is bad replace l, retaining Z. Two good children finish. At r=l+1 the largest score in W cannot exceed the smallest in Z, even when the groups share the boundary row. This is an explicit way of finding a two-group certificate with logarithmically many threshold trials.

**Exact next slope.** Begin at −n. Every event is a difference ratio with reduced denominator at most n−1 and numerator of absolute value at most n−1. If the finite endpoint is u/v in lowest terms with v positive, take
$$ s=\frac{u}{v}+\frac1{nv} . $$
A larger distinct event differs by at least 1/(v(n−1)), so this is strictly inside the next order interval. The integer score has coefficients nv and nu+1, optionally divided by their common divisor. The initial order is valid back to negative infinity. At each later trial the scores have the same order back to the last event, with weak inequalities at that event. The new witnesses therefore cover the whole stretch from the preceding boundary to b. If b is infinite, the remaining directions all fail. Otherwise b strictly increases from one iteration to the next because the trial has no ties between distinct rows. There are finitely many events, proving exact termination. The engine creates its proposed slopes from bad groups without first constructing the grid's event list.

The conventional comparison builds all grid events in advance and tries a representative after each in increasing order. Both are complete. The number of trial orders on the square is at most one plus (2n−1)(n−1), before reducing equal ratios. A trial sorts n² scores, asks logarithmically many child feasibility questions and, for the jump method, inspects up to |W||Z| cross pairs. Integer coefficients are O(n²), scores O(n³), hence their bit lengths are O(log n). This is a bound within a finite two-coordinate model. Higher-dimensional coefficient domains and continuous input specifications require separate arguments.

## 4 · The recorded fee case

In integer_fee_2_7_0 the solver saw 49 labels and no fee formula. The failed order x−7y produced witnesses containing the smaller triples

- W = {(1,5),(3,5),(3,6)}, with labels 1,0,1.
- Z = {(1,1),(1,3),(2,3)}, with labels 0,1,0.

In each triple, neither coordinate alone can determine the label because each coordinate has a tie with opposing requirements. For r≤−1 we have max over W equal to 3+5r, and min over Z equal to 1+3r. Their required strict reversal fails through −1. The actual recorded larger groups give the same endpoint. The next test uses the score 7x−6y. It finds the decision
$$ 7x-6y\le -11 \quad\text{and}\quad x\le 3. $$
On the original grid this gives exactly the required positive rows. At (4,8) the plan returns zero, even though the fee comparison requires one. A simpler fit, 3x−2y≤−3, is exactly the rearrangement of the original fee inequality 2y+1≥3x+4. This last step uses the generator as an external mathematical specification. Finite agreement alone could not prove it.

**Limits on identification.** If the observed problem specification is merely the finite table, any two extensions agreeing there are observationally indistinguishable. A rule selecting one must use a further assumption or seek distinguishing information. A preference for a short formula is a hypothesis. It does not turn finite agreement into a proof over an infinite domain.
