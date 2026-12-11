# The Shape of a Problem · V27
## When necessary information determines what to construct
11 December 2026 · Research checkpoint · Internal proofs and reproducible experiments

**Main finding.** In a restricted but general class of problems, we can derive the shape of a useful construction before knowing its value. Ask of every proposed ingredient, “What must the rest of the construction remember about this ingredient for it to contribute anything?” If everything it contributes is already forced, remove it. If two ingredients are forced to be identical, merge them. Applying both tests recursively can leave only one possible structure.

In the clearest example the program received two collections of triples. It was not given a rectangle, a cycle, an invariant formula or a group law. It found the familiar four-entry Latin-square configuration called an intercalate. We then derived rules that force this shape up to renaming. These stronger rules were developed **after** seeing the first search. On all 22 classes of Latin squares of order six, the resulting pattern distinguished 200 of 231 pairs. Five records cannot improve the result in this language. Six records gave five further patterns and separated 28 additional pairs. Three pairs provably require more than six records within the model.

**Negative evidence.** Ordinary methods were often much cheaper. The first experiment found no graph pair that needed the nonlinear operation we were studying. The second search required an explicit language of copies and equalities. We did not construct that language autonomously from prose, prove mathematical originality or demonstrate amplification. The human pilot remains unrun.

## 1. The research question after V26

V26 showed how requiring a conserved value can create avoidable obligations. A set of equations that stays true can suffice. But the researcher still selected the new kind of object. V27 asks whether a failed distinction can force the *next construction* and its inputs.

There were three stages. First we froze a search over supplied numerical observations and relations. Its graph transfer exposed a limitation. Then we removed supplied actions from a second input format and asked which entries of copied records must be identified. Finally we used failures of simpler constructions to constrain the search before candidate evaluation. Each exploratory change has its own protocol. There is no pooled success rate.

### A concrete example to read first

A Latin square has one symbol per cell. In each row and in each column, every symbol occurs once. Write each entry as (row, column, symbol). Names can change independently in the three roles. A row label need not mean anything as a symbol label. The task is to prove that two squares cannot be matched by such renamings.

Start by drawing four records. We allow repeats and sum over all choices. Which slots should be required to agree?

| Record | Row | Column | Symbol |
|---|---|---|---|
| 1 | a | b | c |
| 2 | a | d | e |
| 3 | f | b | e |
| 4 | f | d | c |

Equal letters mean a shared value. Different letters are allowed to coincide. Why this arrangement?

1. If the other records remember only two slots of a record, the remaining slot is uniquely determined. Summing over it contributes a factor of one. Remembering one slot contributes exactly n completions. Remembering none contributes n². So in a *smallest* distinguishing count all three slots of every record must be used elsewhere.
2. No pair can share two slots. If it did, the two records would be the same, so we could merge them and use fewer records.
3. Each record therefore needs three different partners. At least four records are needed. With four, every pair must share exactly one slot. No three records can share one slot, because the fourth would also need a partner in that slot and two records would then lack room for their other two partners. Equivalently each slot partitions four positions into two pairs. The three slots must use the three different pairings. This forces the table above, up to ordering the records.

The returned number is n² + 4I, where I counts 2×2 subsquares on two symbols. If either row or column collapses, the Latin property forces all four cells to coincide. Otherwise the two rows and columns form such a subsquare, with four choices of first cell. For the order-four addition and bitwise-XOR tables the search returned 32 and 64, giving 4 and 12 subsquares. The count is preserved by renaming, so its discrepancy proves inequivalence. Equal counts do not prove equivalence.

The important point is the path to the object. A necessary interaction at each record becomes a constraint on the incidence structure of an entire proposed proof. A second obligation, avoiding forced duplication, turns that constraint into a construction.

## 2. General principle and scope

### 2.1 Removing a redundant ingredient

Consider a sum of products of factors indexed by variables. Choose one factor, keep its shared variables fixed, and sum out its private variables. This gives a function on the shared variables, its boundary. The rest of the product depends on that factor only through this function. This follows by regrouping a finite sum. The same argument holds for absolutely integrable products over product measures when the indicated partial integrals exist almost everywhere, by Fubini. Nothing in this argument requires linear state transitions.

If this boundary function is a common constant in both instances being compared, deletion multiplies both smaller counts by the same constant. It cannot create a first difference. More generally, if it has a common expansion into admissible cheaper boundary expressions, at least one cheaper substitution must distinguish whenever the original does. The replacement must preserve the same free variables and their measure. Jointly summing a whole subcollection gives the same test for an entire proposed lemma. This is ordinary variable elimination applied backwards as a necessary condition for construction.

A nonconstant boundary need not be useful. The outside factor can still annihilate its variation. For example the sum of x over x=±1 vanishes, while the sum of x·x is two. Nor is equality of individual marginal counts enough to remove a factor if the shared marginal varies with its argument. Removing a nonconstant common function can destroy correlations. The code uses only certified constant deletions.

### 2.2 Exact model for anonymous records

A record has d typed slots. Each sort has a finite domain, of the same size in both inputs. Let R(x) be a multiplicity. A construction takes k copies, equates selected slots of the same type, multiplies multiplicities and sums over assignments. Equivalently it counts ordered choices of k records with replacement satisfying the required equalities. A pattern is one partition of slots per sort. Its link cost is total slots minus total blocks, the minimum number of independent pairwise equalities. Copy order does not affect the count. A relabelling is one bijection per sort applied consistently. Every count is invariant by change of summation variables.

**Completeness at fixed degree.** For this fixed schema and domain, the span of counts through k is exactly the space of invariant polynomials of total degree ≤k in the entries R(x), over characteristic zero. Constants are included. Indeed a monomial is a list of record coordinates, including repetitions. Averaging it over all sort permutations yields a nonzero constant times the sum for its *exact* equality pattern, which also requires distinct blocks of each sort to be different. Each possible renaming is equally represented by the group action. Expand the factors enforcing unequal blocks as 1 minus equality. This gives a linear combination of allowed counts at the same degree. Averaging fixes an invariant polynomial, proving the claim. The converse follows directly from the definition of a count. Unrealisable exact patterns contribute zero. This is a standard orbit-sum and partition-inversion argument.

Thus if all tested counts through k agree, **no polynomial invariant of that degree in this representation** can do better. Arbitrary postprocessing of the full vector of those counts cannot separate it either. Direct comparison of labelled input is outside this bound. For two finite nonnegative integer bags of equal size m, exact patterns of m draws can include choosing every occurrence, but repeated coordinates complicate an argument by support alone. A safe general finiteness bound follows by taking the product of squared distances to the finite relabelling orbit of the first input. Its degree is at most twice that orbit size. This is a very expensive existence argument.

### 2.3 Necessary constraints, derived before counting

For the following two rules assume one separate sort per slot. Then a record's own slots cannot be linked internally. For every set S of slots, inspect the number of completions of each partial tuple on S, including zeros.

- **Uniform projection.** If both inputs give the same constant number of completions for every assignment on S, no record in a minimum-copy distinction can have shared slots exactly S. The uniform sets are downward closed. If the currently shared slots together with *all remaining unprocessed slots* are uniform, prune that partial construction now.
- **Determining projection.** If specifying slots K identifies at most one occurrence in each input, no pair of records in a minimum-copy distinction can share all of K. The other slots must agree as well. Merge the records, inheriting all their equalities. This is a bijection of satisfying assignments with those of a smaller pattern. The rule uses occurrence uniqueness. With multiplicity m>1 a duplicated occurrence choice can instead carry weight m². The code checks multiplicities.
- **Disconnected pattern.** Counts factor across disconnected components. If all smaller counts agree, a disconnected construction cannot be the first difference. This test also works with repeated sorts. The second study implements it. The stronger subsequent generator uses only the first two rules and symmetry of copies.

These reductions are justified at increasing copy budgets after agreement at all smaller sizes. A failed attempt at one expression alone does not justify them. The stopping measure is copy count in the proof of soundness and the finite number of slot partitions in the search. A pattern passing the tests is only a candidate.

**Interaction bound.** If every projection of at most t slots is uniformly matched and every u slots form a key, each record needs at least t+1 shared slots, while any partner can share at most u−1. For u≥2 this forces

    k ≥ 1 + ceil((t+1)/(u−1)).

For u=1 no partner can share even a single slot. More precisely, if in slot j the sizes of its shared blocks are b, summing b(b−1)/2 over all blocks and slots costs at most (u−1)k(k−1)/2 pair coincidences. These are necessary conditions, not existence theorems. In Latin squares t=u=2. At k=5, every slot has blocks of size at least two. Its cheapest split is 3+2, costing four coincidences. Three slots need at least twelve and only ten are available. Consequently **any two Latin squares of the same order agreeing through four records agree through five**, however large the order. This applies to arbitrary invariant polynomials in their incidence arrays by the preceding argument.

### 2.4 What the mechanism constructed

The generator infers all uniform projections and keys from each pair. It constructs a partition for one slot at a time, updating which slots each record shares and which slots each pair already shares. It applies the two necessary conditions before adding another slot. At full length it quotients by permutations of the copies. Surviving patterns are evaluated by indexing compatible records on slots already bound.

For the two Latin tables, no complete candidate was evaluated at sizes one, two or three. At four, the generator visited 165 partial extensions, cut 121 on uniformity and 28 on keys, completed six labelled patterns and identified them as a single construction. That construction forced the two-symbol rectangle described above. This is stronger than assigning a high score to a familiar object after generating all formulas. Nevertheless the equality grammar, uniformity test, key test and table formalisation were supplied. We did not ask the system to invent the idea of an equivalence relation.

## 3. The first experiment and why it changed the investigation

The original frozen study took integer observation vectors, a constant 1, integer linear operators A and a signed query g. Can a constructed observation f satisfy gᵀf≠0? In examples this compares sums on two structures, two states, or two weighted samples. The grammar permits linear combinations, applications of the operators, and pointwise products. Cost here is nesting depth of binary products, with unary actions free in that depth measure but charged in actual work.

Let V₀ be the linear closure of the seeds under every operator. Let Vₖ₊₁ be the linear and operator closure of Vₖ and all pointwise products of pairs from Vₖ. Bilinearity proves by induction that Vₖ is the span of expressions of product depth at most k. Bases can be chosen from actual expressions. All spaces are finite dimensional. Equal consecutive spaces imply closure forever.

**Backward test.** Suppose g annihilates Vₖ. Generate the span H of g under the transposed operators. For basis columns U of Vₖ, a distinction at the next depth exists exactly when for some basis element h of H,

    Uᵀ diag(h) U ≠ 0.

Indeed a final string of linear actions can be pulled back through the pairing with g. A nonzero matrix entry selects both factors and the word of actions to perform after multiplication. Conversely if all entries vanish on a basis of H, every possible product followed by linear actions fails. This test generates an operation, operands and a context together. It need not be cheap. A negative answer certifies just this layer unless V is closed. The solver retains neutral products for the next layer. Deleting every term with zero current score would already lose x² when the two samples are {0,2} and {1,1}.

**Examples.** A pair of equally probable outcomes 0 and 2 has the same mean as two outcomes 1 and 1. In the lottery chains, the solver selected the square and then applied the relation one, two or four times as needed. Squaring the already equal means would fail. On the Boolean cube with signs given by parity, every product omitting a coordinate cancels by flipping that coordinate. On the m-th alternating binomial difference of the observations 0 through m, every polynomial of degree below m vanishes under the query and the m-th power yields (−1)^m m! by finite differences. For m≥1 the exact minimum binary multiplication depth is ceil(log₂ m), by degree doubling and a balanced product. The solver reproduced depths through four. These give unbounded families with provably neutral intermediate steps.

**Conventional comparator.** Partition states by seed values, repeatedly splitting by each row's total weight into each old block. If the query has nonzero block sum, a block indicator separates. Such indicators are expressible by polynomial interpolation on the finite tuples of distinct values, then refinement uses image vectors of existing indicators. At stability the block-constant functions form a closed space containing all seeds. This proves the same unrestricted grammar decision. It does not give the same minimum-depth expression. The refinement code returns the partition trace, not an expanded polynomial.

| Inputs | Outcomes | Fixed ms | Backward ms | Refinement ms |
|---|---|---:|---:|---:|
| 34 development tasks | 8 seed, 3 additional linear, 15 product, 8 impossible in grammar | 4.43 | 3.85 | 0.71 |
| 246 unmarked graph comparisons | 86 linear, 160 closed failures | 17.04 | 29.36 | 12.10 |
| 160 follow-ups with a mark | 4 linear, 156 closed failures | 2,452.95 | 3,151.00 | 188.30 |

These are sums of three-run medians. Development product successes by depth were 6,4,3,2. Seven hidden queries identify opposite residues under squaring, and one has a zero signed query. The two intended joint-observation cases were solved linearly by a reversal operator. Those are failed challenge designs. Initialising at residues 0 and 1 also made all seven positive residue controls immediate.

We enumerated the 156 unlabelled simple graphs of order six, took all 90 distinct pairs with equal sorted degrees and included a reversed copy of every class. Start only with the constant, the adjacency operator on the disjoint union and a difference of totals. When closure fails, introduce all possible marked vertices, an equality seed testing current=mark and sum at the marks. This second-index operation was specified in advance. All four unresolved distinct pairs yielded three adjacency applications to equality, hence a trace of the cube, without a triangle formula as input. Each difference was −12. Every relabelled control remained indistinguishable. No graph case needed a product. Closure failure alone never certifies graph isomorphism. Ordinary permutation search decided all 246 in 94.20 ms. Graph encoding added 6.92 ms unmarked and 74.89 ms marked, shared across procedures.

On development inputs backward testing built 416 forward products versus 688 fixed, while adding 774 pair tests. On marked graphs both built 32,060 and guidance added 177,536 pair tests. It was a poor strategy there. The failed linear layer in this setting suggested a different question. Can we derive which occurrences of a variable must be identified, starting from records rather than supplying a mark or an action?

## 4. Exploratory record study

We froze a new collection and two enumerators after seeing section 3. The fixed method constructs all typed partitions in increasing copy count and then link count. It stops at the first discrepancy. The matched guide generates the same ordered list and skips evaluation for disconnected patterns and, for distinct sorts with matched uniform one-slot marginals, patterns having a record with fewer than two shared slots. At this stage skips occur **after** formation. The later inverse generator in section 2 prunes partial patterns before completion.

One conventional comparator tabulates exact equality types of every ordered sample. Partition inversion guarantees the same first copy count. It can also find a guaranteed relaxed witness by taking a discrepant exact type with fewest blocks, since all strict coarsenings then agree. This need not minimise links. Another comparator performs direct renaming with rejection as soon as completely mapped records overfill any target multiplicity. All pairs here have equal sizes so a full injection meeting the capacities proves equivalence.

| Collection | Distinct pairs | Renamed controls | First distinctions | Exhausted on distinct |
|---|---:|---:|---|---:|
| Binary 3×3 tables | 2 | 36 | 2 at k=3 | 0 |
| Binary 2×2×2 relations | 18 | 46 | 18 at k=2 | 0 |
| Order-four Latin tables | 1 | 1 | 1 at k=4 | 0 |
| Frequency lists | 2 | 0 | 2 at k=3 | 0 |
| Directed cycles | 2 | 0 | 1 at k=3 | 1 |
| Reused graph pairs | 4 | 4 | 4 at k=3 | 0 |

For the first two rows we enumerated all binary arrays up to separate permutations on each axis. We kept every pair with matching sorted one-slot totals and one reversed copy per class. These are matched-margin controls. Some singletons were tested only against copies. The previous four hard graph pairs were selected because they resisted unmarked observation. They are diagnostic reuse, not new transfer.

- **Tables.** For masks 171 and 283 the selected triples of records were (a,b),(a,c),(d,b). Summing gives the sum over occupied cells of row total times column total. The two answers were 16 and 17. Separate degree lists lose their association at each occupied cell.
- **Triples.** For masks 25 and 37 the first two records agree on slots one and three. The sum of squared joint multiplicities is 3 versus 5. The winning projection was not specified.
- **Frequencies.** Lists (1,5,6) and (2,3,7) have equal totals and squared sums. Three coincident labels produce cubic sums 342 and 378. The second pair yields 368 and 416.
- **Cycles.** One directed six-cycle versus two directed three-cycles yields a three-record cycle count of 0 versus 6. One directed ten-cycle versus two five-cycles defeats the whole four-copy grammar. The direct method succeeds. Closing a five-step walk gives 0 versus 10, so the minimum is exactly five by exhaustion and this explicit extension.
- **Graphs.** The unlabelled edge records yielded (a,b),(a,c),(b,c), giving 0 versus 12 for all four pairs. The three-copy cap was sufficient for these comparisons. This reconstructs the statistic previously obtained by supplying a mark, now by selecting equality links on raw edges. The graph cases were known before this study.

### Cost and strength of the controls

| Method across 116 inputs | Work | Seconds |
|---|---|---:|
| Fixed contractions | 183,214 tested, 172,220,326 row scans | 69.595 |
| Matched guide | 128,791 tested, 57,379,196 row scans | 24.986 |
| Exact equality histograms | 510,910 ordered samples | 0.893 |
| Direct relabelling | 5,332 recursion nodes | 0.096 |

One pass, common process. Both enumerators formed 184,190 candidate patterns including untested tails. The guide skipped 36,661 disconnected and 17,762 leaf cases. Agreement was exact on first count and first expression, including controls. The strongest comparisons are decisive against a broad efficiency claim. The cheapest procedure answers equivalence without supplying a smallest expression. Histograms solve the copy-minimum question much more cheaply on this collection, with a different output. The 87 controls force large enumerations, so the totals are not representative of an unknown application mix.

The later inverse generator was run on the 106 eligible cases where slots have separate sorts. It visited 107,184 partial extensions, completed 50,244 labelled patterns, evaluated 4,905 after symmetry reduction and used 342,818 indexed lookups in 2.582 s. The original fixed enumeration on those inputs tested 177,259 in 66.734 s. The histogram method took 0.783 s and direct search 0.063 s. The new generator changes the join routine and performs symmetry reduction, so this is not a pure pruning ablation. Its order-four Latin comparison alone took about 1 ms after the structural rules were supplied, versus 17.65 s fixed, 1.74 s matched guide, 0.267 s exact histogram and 0.049 s direct. This is an exploratory, highly favourable example. It cannot price the work of formulating the rules.

## 5. Trying to break the construction

The next question is whether the forced shape is also sufficient. We generated reduced Latin squares with fixed first row and column and partitioned them by isotopy, meaning independent row, column and symbol renaming. These roles cannot be swapped. For any choice of source first row and column, assign their intersection symbol zero and permute the remaining symbol names. The requirement of reduced form then uniquely orders rows and columns. This enumerates all reduced members of an isotopy class. Our independent check instead chooses the first row and a column ordering, recovers the symbol map and sorts the rows. Class counts agree with [McKay's combinatorial data](https://users.cecs.anu.edu.au/~bdm/data/latin.html).

| Order | Reduced squares | Classes | Pairs separated by four copies | Pairs still tied |
|---|---:|---:|---:|---:|
| 4 | 4 | 2 | 1/1 | 0 |
| 5 | 56 | 2 | 1/1 | 0 |
| 6 | 9,408 | 22 | 200/231 | 31 |

Order four includes the construction example. Order six has only nine distinct values of the four-record count. The 31 ties are genuine inequivalent pairs. The dedicated rectangle loop needed about 0.45 ms for the 22 representatives versus 7.60 ms for generic indexed evaluation. Generating the 9,408 squares took 2.31 s and their classification 0.45 s, plus about 5.4 ms to recheck constraints on representatives. These are shared setup costs.

**Repair, separately frozen after observing the ties.** Apply the same generator without new features. At five copies no allowed completion survives. At six it visited 57,246 partial extensions, discarded 45,684 for uniformity and 10,441 for keys, and completed 840 labelled candidates. Quotienting by copy permutations left five patterns. Generation including symmetry reduction took 1.65 s and evaluation on all representatives about 0.20 s. The extra counts resolved 28 of the 31 ties. The discovery cost is substantial compared with already having the classes.

**Exact obstruction.** Representatives at zero-based indices 2, 16 and 18 in latin6.json are pairwise inequivalent. Their common vector is (72,540,972,108,108,108) for the four-copy count followed by the five six-copy counts in extend.json. The independent checker enumerates partitions without singleton blocks and excludes any pair of records agreeing twice. It verifies that the recorded representatives cover every surviving pattern up to six, then recomputes counts by assigning rows and columns and testing the implied symbols. By deletion, merging and the invariant-polynomial span argument, all three pairs agree on *every* invariant polynomial of total degree at most six in the three-index incidence array. The direct class check separates them. We make no claim about the exact next degree.

Hence within this model, among 231 pairs the first possible degree is exactly four for 200, exactly six for 28 and greater than six for three. This is an internally checked finite classification of comparisons, not 231 independent problem-solving trials. The search for configurations stopped at the predeclared six-copy limit. No claim that the same construction is effective for arbitrary orders.

## 6. Audit, costs and related work

**Integrity.** The V26 local checkpoint manifest was checked before research. The original V26 continuation was preserved byte-for-byte with its nested history. The strategy guide is unchanged. The primary study and each subsequent study have separate plan and code hashes. These are local checks, not external registrations. Python 3.12.16 and SymPy 1.14.0. Reproduction instructions and field definitions are in README.md.

**Checking.** The first verifier replayed all 440 input-stage comparisons, checked positive expressions, lower-depth failures by separate exact matrix spans, closed negative bases, partition traces and graph comparisons. It took 32.43 s. The record verifier recomputed equality profiles using bit masks of slot agreements, tested all cheaper link budgets on successes, and checked direct equivalence separately, taking 1.42 s. The Latin verifier checked residual pattern coverage, class membership and counts in 1.82 s. These are internal alternate implementations, not external review.

**Cost boundary.** Primary runtime 18.35 s including repeats and writing results, peak process RSS 14,080 KiB. Record experiment 95.60 s and 10,880 KiB. Inverse run including generation and classification 5.37 s and 13,952 KiB. Extension RSS 10,240 KiB. Initial data generation took about 95 ms and 16 ms in the first and second experiments. Primary expression successes are replayed within their timings. Separate verification, human formalisation, reading, coding, prior attempts, interpretation and imports are outside the arm comparisons. Primary largest observed reduced pivot entries were 14 bits on development and 13 bits marked. These are not peak intermediate bounds. Longest returned expression tree had 31 nodes and ordinary depth five. A record count is at most m^k on m records, at most 65,536 in the second study and 36^6 for the order-six extension. Enumerating all partitions for d distinct sorts uses Bell(k)^d candidates at k. The inverse method inspects 2^d projections, can still incur this growth and explicitly tries k! copy orderings per surviving labelled pattern. Indexed joins can still take exponential work. No complexity improvement outside these tests is asserted.

**Prior art.** The project uses established constructions. In particular, the familiar four- and six-entry Latin patterns are independently documented. The coding-theory comparison was made after the experiments.

- [Gruner and Huber, Fig. 2 and accompanying discussion](https://arxiv.org/pdf/1306.5111) study full configurations and stopping sets in transversal designs, including the small Latin patterns. [McKay and Wanless](https://users.monash.edu.au/~iwanless/papers/manysubsqJCTA.pdf) study intercalates. We do not claim to have introduced these configurations.
- [Dell, Grohe and Rattan](https://drops.dagstuhl.de/storage/00lipics/lipics-vol107-icalp2018/LIPIcs.ICALP.2018.40/LIPIcs.ICALP.2018.40.pdf) connect tree homomorphism counts and colour refinement. [Kiefer](https://arxiv.org/abs/2009.01217) surveys established linear techniques for weighted automata. [Probabilistic bisimilarity as testing equivalence](https://www.sciencedirect.com/science/article/pii/S0890540117301864) gives context for branching observations.
- [Lovász's graph homomorphism treatment](https://lovasz.web.elte.hu/bookxx/hombook-almost.final.pdf) provides context for quotient patterns and injective counting. [Maron et al.](https://haggaim.github.io/projects/Invariant_and_equivariant_graph_networks/poster.pdf) use equality-pattern bases for permutation symmetry. [Valiant](https://www.cs.purdue.edu/homes/pvaliant/thesis.pdf) discusses symmetric properties of distributions. The present experiments use complete enumerations rather than estimating a statistic from random samples.

The contribution to this project is the connection between local necessary information, automatic construction of the overlap pattern and an exact certificate of its insufficiency. This is a research synthesis. A literature search does not establish priority.

## 7. Where the boundary moved

V25 could often say what a new test must overcome. V26 could choose products inside a supplied proof requirement. V27 can sometimes infer which parts of several objects must be shared and construct the resulting pattern, even when the statistic is not supplied. It can also explain why an entire next level cannot help. Choosing the right primitive language remains external.

The next experiment should test **whether the system can derive a useful notion of sharing from the original problem itself**. Give it tasks in which literal equality, equality after a map, opposite signs, shared witnesses and order constraints compete. Include continuous examples where the boundary is a function or integral. Require the original return implication, a cheaper conventional baseline and an explicit example where the most tempting construction is irrelevant. An informative failure would be a valid certificate that all available interfaces miss the needed information. A poor search alone is inconclusive. Avoid turning the three Latin ties into a separate optimisation programme.

No new human or weaker-model data. The last full public olympiad day was V26. The original positive-upper-slack question and historical open problems remain open.
