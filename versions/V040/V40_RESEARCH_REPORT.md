# V40 | When can several observations become one mathematical object?

12 December 2026 · Shape of a Problem

**Result.** The unequal case that broke V39 has a verified optimal plan of cost 14. V39 combined every variable on the most expensive path into one proposed switch. That set also contained the data needed at the end of the path. V40 separates variables by what changing each one does to the answer. It finds the first switch on inputs 0 and 1, then asks the same question again inside each branch.

The useful distinction is between **forming an object**, **pricing its use**, and **finishing the obligations it creates**. The first two steps have exact tests here. Even passing both can leave an impossible branch.

## 1. Constructing an object from interchangeable changes

Input is a gate list for a total Boolean function on independent, freely assignable bits. A deterministic adaptive algorithm must return the exact output. It pays each queried bit's positive integer price, added along the worst path. All preprocessing is measured separately. No hidden block, role, or tree is supplied to the solver. We explicitly supply a search language based on flips and parity. The benchmark generator deliberately creates opportunities for it.

At a residual function f, discard irrelevant bits. Assign bit i the function

    Δᵢ f(x) = f(x) XOR f(x XOR eᵢ).

Two signatures agree exactly when flipping both bits preserves f everywhere. This follows by cancelling f(x) and translating x by one flip. Equality partitions the variables. Within each class G, pair flips generate all even changes, so only the parity of G can matter. Conversely every parity-only group lies within a class. Canonical ordered decision diagrams let us compare function IDs after computing one derivative per candidate. No subset enumeration is needed. The diagrams themselves may be exponential.

This construction has a broader form. For variables in the same finite abelian group, compare the entire maps (x,t) ↦ f(x+t eᵢ) for arbitrary output labels. Equality gives invariance under transferring t from one variable to another. Transfers connect every assignment with the same class sum, by moving each coordinate's difference into one designated coordinate. The class sum therefore suffices. With unequal domains, constrained inputs or restricted translations that argument needs a new connectivity proof.

**Exact cost preservation.** Price each disjoint class sum at the total cost of its members. Any sum tree expands to an original tree at that price. In reverse, simulate any original tree on an input of sums. Answer zero on all but the last distinct member requested in a class. On the last, buy its sum and give that value. Cache replies. Any unfinished class can still be completed to its prescribed sum. Each path is thus consistent with a real input and every charged class was read in full on that path. The simulated tree costs at most the original worst case. This proves equality of optima, including singleton classes. It licenses forming new classes after every restriction. It gives no such guarantee for average cost, correlations or overlapping purchases.

## 2. Pricing the next operation exactly

Expand the sign function (−1)^f in Walsh characters. A double flip preserves it iff every surviving mask contains both bits or neither, by uniqueness of the expansion. Thus every mask takes all or none of G. In particular the intersection of maximum-weight masks is a union of entire classes.

Let D be maximum surviving mask weight. Every decision tree costs at least D since each leaf indicator expands only on subsets of the bits read along that path. Let c be class price, E the largest weight avoiding G, and I the largest weight including G. Use negative infinity for empty families. V39 already computes E by excluding any one member. Write the sign function as A + χ_G B with A and B independent of G. The two residuals are A+B and A−B. A nonzero coefficient in either component survives in at least one residual, since addition and subtraction recover both components. Consequently

    c + max(D₀,D₁) = c + max(E,I−c) = max(D,E+c).

**A query fits the one-step bound at budget b ≥ D exactly when E+c ≤ b.** This uses the heaviest surviving term below the top that avoids the class, even if it lies many levels down. At b=D we can compute signatures only on the forced set. With slack we must reconsider all classes.

For a complete budget test, accept if remaining support fits, reject if degree exceeds budget, then try each eligible class including singletons. Accept any move whose two children both fit b−c, recomputing classes and memoizing by residual and budget. The cost proof ensures an optimal class move exists whenever a nonconstant state is feasible. Induction on remaining variables proves completeness absent resource stops. The fast experimental heuristic instead considers only nonsingletons and demands strict improvement in worst residual support including purchase price. A miss there carries no impossibility claim.

## 3. Why recursion is indispensable

Encode a four-bit function by the integer whose bit x is f(x), with input 0 least significant. For mask **970**, unit prices, D and optimum are both 3. Its surviving masks are 0,1,4,5,6,8,9,10,12,13. Input 0 passes the test with E=2. But the zero branch has table 960 and needs three further reads. The other branch, 975, needs two. This first choice costs four. To make the failure a genuine group, double all prices and replace input 0 with the XOR of two independent unit bits. The class has price two, E=4 and D=6. The optimum remains six by the simulation proof, yet this eligible class first costs eight. The lifted example is a deduction.

Independent enumeration of all 32,768 four-bit tables modulo output complement found 663 with a nonsingleton relevant class. Across 129,863 class moves per pricing, the identity and quotient optimum held throughout. Unit prices gave 30,508 tight functions and 432 eligible moves on tight functions that fail the true budget. Prices (1,2,3,4) gave 30,308 and 156 respectively. These are counts of moves, not distinct failures by function. Enumeration took 2.10 seconds. Complement preserves costs, support and classes.

## 4. Gate-list experiments

The 48 new weighted cases use random variable renaming, gate argument order and switch implementations. Four unequal leaves combine ANDs by XOR. Twelve cases each use ordinary unequal leaves, a shared data term, a child control reused as data in the opposite branch, or triple controls. In the reuse family a pair can become valid only after conditioning. All four families share an engineered architecture. They test recovery under variations, with no claim of blind general invention.

| Method | Reached D out of 48 | Seconds | Work across cases |
|---|---:|---:|---|
| V39 grouped direct diagram | 43 | 0.025 | At most 423 allocated nodes per case |
| V39 whole intersection | 0 | 0.147 | 48 rejected parity hypotheses |
| All pair flips with greedy ranking | 36 | 2.593 | 63,456 pair checks |
| Derivative classes alone | 48 | 0.256 | 5,772 derivatives |
| Classes with degree filter | 48 | 0.354 | 2,136 derivatives |
| Follow-up complete budget test | 48 | 0.512 | Includes singleton choices |
| Follow-up best of five diagram orders | 43 | 2.307 | Includes failed builds |

All five direct misses involved reuse. Best costs versus optimum were 48/46, 39/38, 42/39, 37/35 and 45/43. Pair search missed the twelve triple cases. No fresh plan needed the spectral filter to beat symmetry alone. It saved 63% of derivative constructions but took longer. Its stronger role was certification and handling scale. On the 12 previous balanced cases it reached 12/12, compared with 11/12 for unfiltered classes and 7/12 for the all-pair implementation, with remaining runs hitting allocation limits. Direct grouped diagrams already achieved 12/12. On 542 inputs the filtered plan cost 40 and used 30 derivative constructions across 31 states. These comparisons concern the implementations here.

On 120 previous small circuits (60 deliberately cancelling), the heuristic reached D on 113, versus 114 direct. On 30 inherited arithmetic and truth-table controls it reached 28 versus 29 direct. The follow-up budget test recovered mask 965 by trying input 2 after a failed choice, attaining three. Mask 24 still needs four despite D=3. Across all 211 cases the complete test found 208 matching plans. The other gaps were s6_0 at 7 versus 8 and s9_0 at 15 versus 16, alongside mask 24. Independent minimax confirmed all 151 cases of at most ten bits, including one balanced selector.

A raw truth-table minimax used 2,155,497 states and 4.21 seconds. A much stronger raw-bit budget comparison using the same budget, support stop and diagram order used 400 states and 0.022 seconds versus 200 states and 0.044 seconds for recursive grouping. The raw budget comparison received D for free and returned feasibility only. Its speed limits any claim based on state counts.

## 5. Accounting, checks and prior work

CPython 3.12.16 x86-64. Timings are single observations. Corrected main sweep took 9.64 seconds including loading, shared ordering and logging, peak RSS 59,216 KiB. Input loading took 0.006 seconds and shared ordering 0.017 seconds over all cases. Main method times include compilation, discovery and reconstruction where applicable, excluding shared ordering. Original sweep took 9.69 seconds. It screened individual prices before grouping, which could fragment a class. Keeping the entire forced set fixed this issue with zero plan changes. Both runs remain available. The follow-up audit took 9.22 seconds, peak RSS 558,496 KiB including independent minimax and five orders. Separate replay checks of plans and raw budget comparison took 0.14 seconds. Generator, report preparation and archiving are outside these solver timings.

Each diagram allows 40,000 allocated nonterminals. Spectral layers allow width 64. Integer arithmetic is exact. The largest logged normalized basis entry in the filtered sweep used 20 bits, excluding transient products, masks and verification counts. Every root witness was checked by signed counting and small spectra by full transform. Plans were reconstructed against diagram roots. Independent traversal also checked the recursive plans by simultaneous flips, branch restrictions and prices. No allocation stop is a mathematical lower bound.

[Ashley Montanaro, A composition theorem for decision tree complexity](https://arxiv.org/abs/1302.4207) provides the general deterministic composition context. [Plaza and Bertacco, STACCATO](https://web.eecs.umich.edu/staccato/files/staccato_paper.pdf) addresses disjoint support decomposition from decision diagrams. We did not benchmark that system. The synthesis here combines a special sum simulation, residual discovery and V39 exclusion prices. No priority or general performance claim follows.

**Next question.** Can we infer a useful object when changes are interchangeable only within a context and no global parity exists? Use task-defined equality of continuations to discover candidate summaries, then separately prove their acquisition costs. Challenge them with an independently specified problem and include a conventional solution. Preserve the human experiment for the user.
