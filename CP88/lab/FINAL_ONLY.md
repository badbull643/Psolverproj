# Whole-proof feedback and reuse of B procedures

## Main finding

In a small supplied proof language the generator can find the divisibility proof with one Boolean per complete submission. A more informative check reduces the number of queries substantially. A second, exploratory experiment shows that saved solutions can be combined by swapping subtrees without labelling the pieces for the swap operator. The tree encoding still provides strong structure.

## What a submission contains

The input consists of D(a,b), D(b,c), the requested D(a,c), the equivalence D(x,y) iff there exists w with y=x·w, and associativity. The original proof was found as follows.

1. Extract child 1 of the equivalence. Replace the slot at [0,0] with statement child 1 and the slot at [0,1,0] with statement child 0. Apply the same positional code to all three statements.
2. Use premise 1 forward at the root, premise 0 forward at child 0 and the associative law forward at the root. In ordinary notation c becomes b·y, then (a·x)·y, then a·(x·y).
3. Submit x·y as the explicit witness. The verifier does not fill it in.

The generator commits to all three parts before receiving a Boolean. It never asks which prefix worked. The checker executes the script, rejects illegal steps, privately caches conversion results and the last rewrite trace, and replays successful proofs through primitive.verify and lab.audit. The latter checks the materialized equality steps on ordinary lists. Both checks trust the supplied axioms and share conversion and scope logic. This is a software interface, not an isolated or constant-time service. No timing is used by the generator.

## How much structure was supplied?

The finite generator uses the earlier B fragment extractor and global marked-slot substitution. It enumerates distinct outputs on the first premise and reuses the corresponding program on every statement. There are 73 such programs in the original case. Sharing is a major prior. Independent choices would give 73³ possible triples before any rewrites. Deduplication on one premise may lose useful programs elsewhere.

Each action is a rule number, direction and one of three positions (root, first child, second child). Three rules give 18 actions. Lengths zero through three give 6,175 scripts. Witnesses are either one of two fresh names or one binary application drawn from the equality laws to an ordered pair of names. That gives six witnesses and 2,704,650 submissions. Order is length, conversion, action sequence, witness. The controller and checker supply binding, equality, inference semantics, program fields, depth limits and enumeration. This experiment did not invent those rules. Only trusted single-domain fixtures with one existential equation per statement are supported.

## Query counts

| Test | Result |
|---|---|
| Original, whole verdict only | Accepted on 2,331,586 |
| Same order with conversion feedback | 63 conversion checks plus 13,906 full checks |
| Whole verdict only at 13,969 | No proof |
| Maximum two actions | No proof in 150,234 |
| Reversed goal, implication only, or identity replacing associativity | Each rejected all 2,704,650 |
| No equality law | No proof in 275,210. This also removes binary witness constructors |
| Three-link chain | No proof by 3,000,000. The natural three-factor witness is outside this grammar |
| Renamed relation with nested argument | Original program succeeded on first reuse |

The staged control asks if a conversion produces licensed, well-shaped equations for all statements and stops at the first such program. It then follows the same script and witness order. The ratio of roughly 167 is a query count, not a runtime ratio. Both searches benefit from checker memoization. A mutation to each of the three parts of the accepted script was rejected separately. Negative results describe bounded searches.

## Exploratory transfer

Two binary changes give four presentations of the same problem. Reverse the equivalence, swap the premises, or do both. The latter changes the local witness numbering. Training on the original and both single changes gives three complete solutions. None replays directly on the combined change. Enumerating products of the three supplied fields gives a proof on attempt eight. Cold enumeration takes 2,040,635. Prior training costs are excluded.

In a follow-up, store complete programs as B objects and swap a single subtree between any ordered pair at the same address, without interpreting the fields. Remove duplicates and originals. Rotate which presentation is held out. The generator receives only the other three programs. Each run gives 17 novel candidates. After three failed original replays, the first valid new candidates occur at positions 1, 7, 13 and 17 respectively. Counts include syntactic domain screening. The held-out cold solution is used only to check the result after selection. All four are rearrangements of one theorem. The crossover method and aligned tree representation were supplied. These are diagnostics designed after seeing the examples, not independent validation of general learning.

## Reproduction

From the extracted directory run python3 blind_trial.py and python3 crossover.py with Python 3.12 and the standard library. They recompute and compare blind.json and crossover.json. The former stores counts, inputs, options and accepted certificates, not millions of failed rows. The latter includes every generated candidate. Earlier suites are verify.py, trial.py, menu.py, probe.py and retention.py. See ELEMENTARY.md for earlier assumptions. No changes to the integrated engine.

A useful next control is to keep the final verdict, vary proof length and tree layout across unrelated tasks, and compare same-address swaps with unaligned swaps and fresh enumeration at equal budgets including training. Record whether the grammar can express each target before attributing a failure to search.
