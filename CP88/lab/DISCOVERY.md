# C1 | Discovering a condition from whole verdicts

**Result.** The engine selected a formula equivalent to closure, named it C1 and reused its stored B representation. This is induction in a supplied finite logical language. It did not invent the language, the question, the name "closure" or a mathematical proof.

## What was withheld

In the previous experiment the checker knew that admissible witnesses could be composed under certain supplied laws. Training here imports neither that checker nor its proof labels. Each input consists of a finite carrier U, a total binary table F and a subset S. The judge constructs a directed edge from a to b if some s in S satisfies F(a,s)=b. It returns one verdict for the entire transitivity claim by checking for edges a→b and b→c without a→c. The learner sees no failing path or step verdict. This tests a finite analogue rather than learning directly from the earlier infinite-domain proof transcripts.

The experimenter chose this relation family to investigate closure. The learner was given S, F, equality, variables x and y, quantifiers and Boolean syntax. It was not given a closure predicate, membership propagation rules or an answer template with the operands preselected. Candidates are one clause with one to three distinct atoms in either polarity and a two-variable quantifier prefix. Terms are variables or one binary application to variables. No conjunctions of clauses or deeper terms. The predicate language, simplicity tie break and disagreement policy are fixed. The primary acquisition pool contains associative operations with identity.

## What it found

The engine enumerated 46,088 candidate formulas. Twelve verdicts covering every subset under addition modulo 2 and 3 left 42 exact fits. The initial simple choice was

    for all x,y, if S(y) and S(F(x,y)) then S(x).

It requested four more verdicts by selecting the most even split among remaining candidates in a supplied pool of 368 cases. The number of exact fits changed from 42 to 24, 10, 6 and finally 2. Cases in order were the subsets {0,2} modulo 4, {0,3} modulo 6, {0,1,2} modulo 4 and {0} on a three-element associative table where 0 absorbs every element. In the last case every edge points to 0 so the relation is transitive. The initial choice demands that every x belongs to {0}, refuting it.

The final two formulas differ by swapping universally bound variables and express the same property even if F is not commutative. Here is the stored formula in ordinary notation.

    C1(S,F) = ∀x ∀y (¬S(x) ∨ ¬S(y) ∨ S(F(x,y)))

In 200 fixed-seed runs of four uniformly sampled questions without replacement, the median number of survivors was 18. Two runs left at most two. This compares label efficiency only. Active selection scores the entire pool at each round. Removing F, S or the third literal left no perfect fit to the 16 acquired examples. One shuffled-label control also had no perfect fit. These checks are restricted to the grammar.

## Independent evaluation after freezing C1

Local protocol 4483c26, learned B object fd2c2ee. Fitting uses bit masks. Testing reloads C1.json and interprets the B tree recursively. The test side includes a direct reference check for closure that is never used by fitting. All subsets were included, including the empty subset, which is closed under the formula. Counts are labelled cases, not statistically independent theorems.

| Unqueried operation | Subsets | True transitivity claims | Initial formula correct | C1 correct |
|---|---:|---:|---:|---:|
| Addition modulo 7 | 128 | 3 | 128 | 128 |
| Three-bit XOR | 256 | 17 | 256 | 256 |
| Composition of permutations of three elements | 64 | 7 | 64 | 64 |
| Composition of all functions on two elements | 16 | 10 | 10 | 16 |
| Total | 464 | 37 | 458 | 464 |

A follow-up after inspecting these results enumerated all associative four-element tables with identity labelled 0, excluding previously seen exact tables. On 155 tables and 2,480 subsets C1 was correct 2,480 times and the initial formula 1,278 times. Tables may be isomorphic under renaming. This follow-up was exploratory.

## Mathematical explanation supplied by the researcher

Suppose F is associative, written as multiplication. If a R b and b R c then b=ax and c=by for some x,y in S. Hence c=(ax)y=a(xy). If C1 holds, xy belongs to S and a R c. This proves sufficiency without requiring an identity.

Conversely, suppose a left identity e exists and R is transitive. For any x,y in S, e R x and x R xy. Thus e R xy, so xy=ez=z for some z in S. This proves necessity without requiring associativity. In particular, in every monoid C1 is equivalent to transitivity of this specific relation, even on infinite carriers. This argument is external to the learner.

The first competing formula agrees on finite groups because a nonempty closed subset of a finite group contains the identity and the inverse of each member by taking positive powers. Conversely, the competing formula forces the identity by taking x=e and y in S, then forces inverses by taking x=y⁻¹, then products by taking y to be the inverse of the second factor. This explains why simple tests missed its weakness.

## Limits established by counterexamples

The diagnostic panel enumerates all 19,683 binary tables on three labelled elements and all eight subsets per table, giving 157,464 cases. It includes acquisition examples and is not a blind benchmark. C1 matched the direct closure reference on every one. Transitivity can diverge outside the assumed class.

* Without an identity, take constant F(a,b)=0 and S={1}. Every object points to 0. Transitivity holds although S is not closed. There were 114 false negatives in 640 associative cases without a two-sided identity.
* With identity 1, take rows (0,0,0), (0,1,2), (1,2,0) and S={0}. The set is closed. Yet 2→1 and 1→0 while 2 does not point to 0. Associativity fails. There were 402 false positives in 1,680 nonassociative cases with a two-sided identity.

## Reuse without the relation judge

The controller asks for the least superset satisfying the learned B predicate, enumerating supersets and checking inclusion. Starting at {2} under addition modulo 6 it found {0,2,4}. Starting at {1,2} under XOR it found {0,1,2,3}. Starting with permutations 1 and 2 in lexicographic order it found all six permutations. The new task and subset enumeration were supplied. The serialized predicate was reused without refitting.

## Reproduction and retention

Python 3.12, standard library. Run python3 learn_concept.py, python3 test_concept.py and python3 robustness.py from the extracted directory. The scripts compare regenerated JSON to the included files. concept.py is the hypothesis generator and B evaluator. verdicts.py supplies finite cases and whole verdicts. induction.json contains the alternatives, query sequence, labels and controls. validation.json and extra.json contain results and counterexamples. CONCEPT_PROTOCOL.md records the initial scope.

The earlier standalone checkpoint is intact. B01/B02 use the CP85 B arena. I07 contrast selection is supplied here as a vote split. G05 stores and reuses C1. The learner does not generate its own information acquisition policy or prove new axioms. No changes to the integrated engine or GitHub repository.
