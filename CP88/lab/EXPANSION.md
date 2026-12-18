# C1 follow-up | Discovering where a learned predicate applies

The new search recovered associativity and a left identity as separate conditions for using C1. It also generated two-sided identity. A seven-element counterexample changed the initial second winner. The experiment shows bounded formula discovery with externally supplied recursive constructors. It does not show that the engine invented its own grammar or proved the resulting theorems.

## Reuse and scope

C1.json stores the prior predicate, with C1(S,F) saying that S is closed under F. For every subset of every labelled three-element binary table, the finite judge builds the relation a R b iff there is an x in S with F(a,x)=b. It checks transitivity directly. C1 is reloaded as a CP85 B object, inspected for its application symbol and variables, and evaluated on the same inputs.

The host poses two searches over properties of F alone. The first asks which property permits C1 to imply transitivity for all S. The second reverses that implication. The training data consist of 19,683 tables and 157,464 subset cases already seen during the previous diagnosis. This is retrospective induction. No truth labels for algebraic properties enter fitting.

The constructor recursively pairs existing terms, permits a third variable, forms equations or two-equation conjunctions, and binds variables. Budgets are four applications of F for one equation and two total for conjunctions. Prefixes above two applications are universal. First-use variable naming and argument ordering reduce duplicate syntax. Enumeration does not claim completeness beyond the emitted expressions. Expression construction, capacities, directions of inference, ranking and a disagreement search are human design choices. This is a different grammar from C1's clause generator. It explores nested terms and conjunctions but omits some old syntax. All old controls remain in the bundle.

## From discrepancy to conditions

A candidate must hold somewhere and have no counterexample in the corresponding direction on those tables. Rank survivors by the number of labelled tables they cover, then by syntactic costs. Table counts weight isomorphic copies. They do not measure how many mathematical consequences follow from a law. The two searches used the same 10,819 formulas. Equivalent formulas can have multiple spellings.

| Measurement | Closure implies transitivity | Transitivity implies closure |
|---|---:|---:|
| Tables violating this implication for some subset | 18,447 | 9,016 |
| Nonempty surviving formulas | 989 | 1,240 |
| Distinct truth profiles of survivors | 49 | 153 |
| Best coverage using flat terms and at most two variables | 27 | 2,107 |
| Initial best coverage | 113 | 2,155 |
| Selected coverage after the extra negative example | 113 | 2,107 |

C2, the leading forward law, is F(x,F(y,z)) = F(F(x,y),z) for every x,y,z. The runner-up covers 91 tables and swaps y and z on the right. It also suffices because S contains both possible witness orders. C2 is one useful condition, not logically necessary. Recursion and the third variable made C2 expressible. A left identity was already expressible with two variables and flat terms in the previous hypothesis language.

The original reverse leader says every pair of elements can be fixed by some common left multiplier that may depend on the pair. The second candidate C3 requires a single e such that F(e,x)=x for all x. Requiring F(x,e)=x as well was generated and passed the training guard, covering only 243 tables. A right identity is unnecessary in the argument below.

## How the initial winner failed

After freezing those candidates, I designed follow-up families to distinguish them. Among 60,000 random tables biased toward fixed cells, the two leaders disagreed on 6,872. No disagreement table refuted the pairwise candidate. A second, deliberately collision-heavy generator found this table on seven elements. This establishes existence, not minimum size.

| F | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| 0 | 0 | 1 | 2 | 3 | 3 | 5 | 6 |
| 1 | 0 | 1 | 2 | 3 | 4 | 3 | 6 |
| 2 | 0 | 1 | 2 | 3 | 4 | 5 | 3 |
| 3 through 6 | 3 | 3 | 3 | 3 | 3 | 3 | 3 |

The first three rows each miss a different single column, so any pair of columns is fixed by one row. No row fixes everything. Take S={4,5,6}. Every edge ends in {3,4,5,6}. Every second step ends at 3, already reachable from every start. The relation is transitive. Yet F(4,4)=3 lies outside S. This one example eliminated one of the 1,240 reverse survivors. C3 then ranked first. Selection used the original ranking and this one rejection, not a retraining on all generated tables.

## External proof, independent of finite fitting

Write F(a,x) as ax. Assume C2 and C1. If b=ax and c=by for x,y in S, then c=(ax)y=a(xy), with xy in S. Thus a R c. No identity is used.

Assume C3 and transitivity. For x,y in S, e R x because ex=x, and x R xy by definition. Thus e R xy, which means xy=ez=z for some z in S. So C1 holds. No associativity or right identity is used. For instance, F(a,b)=b on two or more elements is associative, has left identities and has no right identity.

These proofs apply even to infinite carriers. They were supplied by the researcher. The program stored candidate formulas and checked finite examples only.

## Validation after selection

Use C2 with a true C1 for a positive conclusion. Use C3 with a false C1 for a negative conclusion by contraposition. Otherwise abstain. Across 966 distinct labelled tables, including structured cases reused from earlier C1 tests, four-element monoids, random four- and five-element operations and tables with a planted left identity, this produced 1,974 positive and 8,365 negative decisions, all correct. It abstained on 11,645 of 21,984 cases. Using C1 alone as a prediction everywhere made 2,483 mistakes. These are unequal coverage policies. This is not a speed comparison.

The checker independently interpreted all 10,819 formulas on eight sampled tables and checked agreement with the packed evaluator. It compared the three highlighted properties to direct property checks across all three-element tables. The labelled four-element monoids with identity 0 include all 156 such tables, not 156 isomorphism classes. See rule_validation.json for group counts.

## Reproduction

Python 3.12, standard library. Run these scripts from the extracted archive in order.

1. python3 grow.py regenerates growth.json and compares it with the frozen search output.
2. python3 distinguish_growth.py regenerates disagreement.json.
3. python3 collisions.py regenerates collision.json.
4. python3 select_growth.py checks the rejection and rebuilds candidate_rules.json as a portable B object containing C2, C3 and C1 in their proposed uses.
5. python3 growth_check.py regenerates rule_validation.json.

Local history has the protocol c099e6c, initial results 3dbe051, failed random search 5ee347d, and frozen rules 6e6a37d. The archive is a snapshot, not Git history. EXPANSION_PROTOCOL.md describes the primary design. DISCOVERY.md and earlier reports document prior controls. Feature continuity includes B01/B02, I02, I07 and G05. No changes were made to the integrated engine or GitHub repository.
