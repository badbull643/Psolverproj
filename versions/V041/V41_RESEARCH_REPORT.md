# V41 | When does a mathematical operation become useful?

Shape of a Problem · 12 December 2026

**A context can make a new operation valid. Seeking that context can still be the wrong first step.** Across 256 elementary cellular automaton rules, 186 admitted a newly exposed binary operation under our search criteria. For 20 of those rules with equal prices and 26 with unequal prices, every cheapest way we tested to reveal and immediately use such an operation exceeded the optimal cost. This survived checking every tie and every order of the selected observations.

The stronger positive result concerns *permission*. Once a group has exactly two distinct effects on all remaining continuations, a solver may replace its individual inputs by one derived operation at its exact acquisition cost. It must retain the freedom to ask outside questions first. Three effects already break this guarantee.

## 1. A worked example

For rule 6, evolve seven cells for three steps and ask only for the middle cell. Number the input bits 0 through 6 from least significant. The program first reads bit 2 under unit prices. If it is one, bits 3 and 6 affect the result through a table with entries 0,1,1,1. These are the values of OR. If that OR is one the answer is zero. Otherwise read bit 1 and evaluate an appropriate two-bit table on 4 and 5. The other branch has a different plan.

The program found OR by comparing continuations. It received neither the two positions nor an OR template. It did receive the complete input-output table, a binary-summary hypothesis, and a search over pairs and triples. The optimal cost is six. The lexicographically first cheapest exposure instead starts at bit 6 and forces cost seven. Another equally cheap choice retains six.

Rule 184 illustrates a different failure. At prices (1,2,3,4,1,2,3) the unique cheapest qualifying context fixes bit 4 to one and reveals OR on bits 5 and 6. Reading bit 4 first permits the optimum of 15. Requiring that OR immediately on the matching branch costs 16. With unit prices four cheapest options exist and one can retain the optimum of six. Prices affect which opportunity is worth using.

## 2. Deriving the operation

Consider an exact task f on a full product of independent bits. A deterministic tree pays positive prices for distinct coordinates along its worst path. At any residual, choose a candidate block B. Each assignment b to B defines the row y ↦ f(b,y) on all outside assignments y. Equal rows are interchangeable. Every sufficient summary of B must separate unequal rows, since some continuation witnesses their difference. Row identity is sufficient by evaluation. This is the standard decomposition-table principle.

If there are exactly two rows, label the row of the all-zero block 0 and the other 1. Reading these labels in order gives a Boolean function g on B. No list of candidate formulas is needed. After an outside observation this partition can coarsen. Repeating the test can expose new operations elsewhere.

### Why a binary operation can be treated as one purchase

Price g at its optimal worst-case coordinate cost D(g). Expanding any purchase into an optimal decision tree for g gives one inequality. For the converse, simulate a raw tree on the outside input and an initially unread value of g. While the restricted g is nonconstant, an adversary can answer a queried block bit of price c to retain residual complexity at least D(current)−c. This follows from the minimax recurrence. Before the cumulative block spend reaches D(g), the residual is therefore still nonconstant and both outputs remain possible. On the query crossing that price, buy g and choose a compatible completion. If the simulation stops earlier, either output can be completed and the raw answer must work for both. The simulated cost never exceeds the raw path cost. Repeated reads can be cached.

Thus the optimum is unchanged. An optimal first action exists among the outside bits and buying g. After any outside bit the solver can start afresh, even choosing a different overlapping group. This is a binary special case of deterministic composition. It provides a justification for pruning raw choices. It does not require buying g first. The proof fails for dependent inputs or when a partial transcript can rule out some of three labels while leaving others unresolved.

### A four-bit obstruction to finishing the summary

Let x=a+2b+4c+8d. The output is bit x of 2022. For block (a,b), the rows in increasing a+2b order are 0010, 1110, 1110, 0100, with columns ordered by c+2d. The minimal summary has three labels.

Read a. If zero, read d and return b for d=0 or the complement of c otherwise. If a=1, read c and return the complement of b for c=0 or the complement of d otherwise. This takes three reads. Each possible first coordinate has a branch requiring at least two more since the residual depends on multiple bits.

A plan committing to finish the summary once it starts must read both block bits, since each single bit leaves two labels possible for either reply. Row 0010 then needs both outside bits in the worst case. Starting outside cannot help. Fixing c=0 or d=0 leaves a three-bit table with five ones. Its top multilinear coefficient is odd, so depth three is necessary on that branch. The constrained optimum is four even allowing outside reads before commitment and repricing after them. The underlying issue is the value of pausing an unfinished concept.

## 3. Deriving prerequisite observations

This exploratory follow-up was designed after the primary results. For Boolean outputs, write each column as a vector indexed by b and XOR its first entry into every entry. Constant columns become zero. Complementary columns have the same normalized signature.

A context exposes exactly two rows iff all surviving nonzero signatures agree and at least one survives. Indeed the common vector labels the rows, and each column is constant, that vector, or its complement. Conversely a binary partition requires precisely this condition.

Choose a nonconstant anchor column y with signature g. For every column t with a different nonzero signature, form the set of outside coordinates where t differs from y. To preserve y and remove every conflicting column, the coordinates fixed to y must meet each of these sets. Conversely any such hitting set works. Enumerating anchors therefore yields the cheapest sufficient context by minimizing total fixed price. With positive prices one need only enumerate inclusion-minimal hitting sets. Relaxing a context while retaining g cannot remove outside relevance already witnessed inside it.

The experiment required more than two rows initially on the chosen block, a fully relevant non-parity operation on two or three inputs and at least two outside inputs still relevant. It compared hitting sets against direct enumeration of partial assignments. Both selected exactly the same minimum including deterministic ties in every case. The solver chooses an observation and a target reply. It cannot choose which reply nature gives. We charge the fallback branch as well.

## 4. Experiments and controls

Frozen primary design. All 256 binary nearest-neighbour rules use rule bit indexed by 4 times the higher-index neighbour plus twice the centre plus the lower-index neighbour. Evaluate the centre after three synchronous steps on all 128 inputs. A second recursive implementation checked all 32,768 outputs. Use 64 seeded independent random tables as controls. Repeat with unit and position-dependent prices. These are two pricings of the same tasks. The automata were specified independently of V40's planted switches. They are a small related family with symmetries, not independent statistical samples.

All adaptive solvers prune irrelevant bits and stop on a nonzero full-degree coefficient because every decision-tree leaf indicator depends only on its path variables. They memoize and stop exploring moves that cannot beat the incumbent. The root-only variant applies the block option at the root then reverts to raw search. The recursive version repeats the discovery step. Both take the first eligible pair or triple in index order with at least two outside relevant bits. The fixed-order comparison minimizes worst cost over variable orders, skipping irrelevant variables and stopping when the known adaptive bound is attained.

| Across 256 rules | Unit | Unequal |
|---|---:|---:|
| Raw minimax states | 6,793 | 7,742 |
| Root-only states | 6,759 | 7,708 |
| Recursive states including operation pricing | 5,893 | 6,662 |
| Returned plans using a group, root-only | 4 | 4 |
| Returned plans using a group, recursive | 16 | 16 |
| Plans using a non-parity group with no initial eligible group | 10 | 10 |
| Adaptive cost below best fixed order | 4 | 4 |
| Raw minimax seconds | 0.076 | 0.083 |
| Recursive seconds | 0.097 | 0.103 |

All adaptive costs agreed on all 640 priced cases. For unit prices the four strict improvements over fixed orders were rules 78, 92, 141 and 197. None used a group in its returned recursive plan. The ten hidden-operation rules were 6, 58, 81, 114, 117, 159, 163, 177, 184 and 226. The state reduction did not yield a runtime advantage. The main random controls used no group and saw no state savings. Usage depends on tie-breaking and the full-degree stop.

### What if we actively seek the cheapest exposure?

Read the selected coordinates until mismatch, then revert to exact raw minimax. On a match, buy the operation immediately and optimize the rest. First choose by total prerequisite price then block, fixed indices, replies and operation. A further audit checks all tied minima and all their orders.

| Among 186 applicable automata | Unit | Unequal |
|---|---:|---:|
| Optimum below cost of all relevant inputs | 52 | 52 |
| First selected read permits optimum | 166 | 168 |
| Entire selected policy optimal | 151 | 156 |
| Some tied policy optimal | 166 | 160 |
| Every tied policy optimal | 140 | 148 |
| No tied policy optimal | 20 | 26 |
| Even the first read fails for every tie | 10 | 12 |

Only 52 cases had room to lose. On these the best tied policy failed in 20/52 and 26/52. This follows because the policy never pays for a bit twice and every minimal prerequisite is relevant, as are the block members. The negative results concern this specific immediate-use policy and search class. They do not rule out a different operation or a later use.

All 64 random tables also admitted a context. Under unit prices 61 required three fixed bits. None had an optimum below full relevant cost. Apparent perfect policy performance here is uninformative. Finding an operation alone is weak evidence of useful structure.

### Checks and computational costs

The independent four-bit audit covered 32,768 functions up to output complement twice, disabling the full-degree shortcut. Each pricing found 2,637 root decompositions and 2,397 plans using one. Independent minimax agreed throughout. The separate commitment audit fixed the low two or three bits as a block. For two bits, 48 of 10,080 three-label functions lost optimality under each pricing. For three bits no three-label loss occurred in this sample. No binary loss occurred. The scripts preserve larger-label failures too.

CPython 3.12.16 x86-64, single-run elapsed seconds. The main sweep took 5.84 seconds including load, root diagnostics, fixed orders, plan checking and logging. Peak RSS was 15,528 KiB. Fixed-order work dominated at about 4.97 seconds. Four-bit checks took 31.09 and 7.98 seconds. Exposure took 5.81 seconds including both searches and evaluation. Across the 320 tables, shared across prices, hitting sets took 1.60 seconds versus 3.96 for direct scanning. Caches persist across cases, including 46,807 hitting-set subproblems. The tie audit took 4.57 seconds including rediscovery. Separate generation, validation and replay are outside these times. Peak reported per-script RSS across the logged main analyses was 27,072 KiB. Timings are implementation observations. Explicit tables cost exponential space in bit count. Minimal hitting sets can be exponentially numerous. Small fixed block size and seven-bit inputs limit transfer.

## 5. Interpretation and prior work

The row criterion belongs to [Ashenhurst-style functional decomposition](https://www2.eecs.berkeley.edu/Pubs/TechRpts/1993/Archive/ERL-93-98.pdf#page=75). The binary simulation sits within [Montanaro's composition framework](https://arxiv.org/abs/1302.4207). Hitting conflicting examples is related to [explanation duality](https://research.monash.edu/en/publications/from-contrastive-to-abductive-explanations-and-back-again/). The project combines these ideas to distinguish discovering a context, forming its operation and choosing when to compute it. No priority claim or external review is implied.

**V42 direction.** Study the information retained by an unfinished operation. Can a cheap partial result eliminate some continuations while leaving the rest unresolved, and can a solver derive when to pause? Use the 2022 obstruction as a diagnostic, retain raw minimax, and include the scheduled mixed olympiad transfer. Human and controlled model studies remain separate.
