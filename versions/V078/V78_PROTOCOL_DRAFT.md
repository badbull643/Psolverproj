# Shape of a Problem · V78 protocol (DRAFT, not frozen)

13 December 2026 · For Daniel to amend and freeze · Uses `moves.py` and `invariance_gap.py` from V77

**Status:** draft. Nothing in it has been run. It becomes binding only after (1) the problems are chosen, (2) the reference values are confirmed, and (3) the code hashes below are recorded in `PROTOCOL.sha256`.

## Question

Do the registered moves transfer to problems that their author did not choose, and when they apply, do they pay against direct search at equal cost? Which moves are core, which are family-specific, and which are dead weight?

## Hypotheses (declared in advance)

- **H1 · Decisions.** For each problem, the routine's gap report and its list of available moves agree with a short hand analysis written by Daniel *before* the run. Disagreements are recorded, not fixed.
- **H2 · Value.** On at least one chosen problem, an escalated move (anything other than direct search) reaches a better answer than direct search within the same budget, or reaches the reference faster.
- **H3 · Cost rule.** "Run the proposed moves and direct search at equal total cost and keep the winner" is never worse than direct search alone by more than the time spent on the losing moves. Report that overhead.
- **H4 · Ablation.** With each core move disabled in turn, classify every move as *core* (its removal hurts on 2 or more problems), *family-specific* (hurts on exactly 1) or *dead weight* (hurts on none).

## Problem selection

- **Daniel chooses 2 or 3 problems** from the shortlist below, or proposes his own, before any engine run on them.
- After selection the author may fix bugs only. Every change is logged in `DEVIATIONS.md` with its reason and the new code hash.
- No move may be added to the registry during V78. A needed but missing move is recorded as a finding.

## Shortlist (choose 2 or 3)

| # | Problem | Rule type | What the registry predicts | Why it is a good test | Reference values |
|---|---|---|---|---|---|
| 1 | **Costas arrays** of order n (a permutation whose displacement vectors are all distinct) | Pairwise on 2-D differences | Gap from the boundary; quotient *may* apply, but the domain is a permutation, not an interval | Classical finite-field constructions exist (Welch, Golomb); the optima have little symmetry | Existence tables; to be confirmed before freezing |
| 2 | **No-three-in-line** on an n × n grid | Polynomial (collinearity) | Gap (affine maps of the plane), quotient blocked (not linear) | Tests whether the conditions stop a move that is unsafe here; a mod-p construction exists outside the registry | Published 2n solutions for many n; to be confirmed |
| 3 | **No 3-term geometric progression** in [1, N] | Multiplicative | Gap (scaling), no registered move | Tests honesty when no move applies; a change of variables (exponent vectors) would be a new move | Exact values computed here by direct search |
| 4 | **Larger binary codes** whose best known codes have small symmetry groups | Pairwise (Hamming distance) | No gap; orbit languages, which V77 predicts will stall | Tests the symmetry-poverty diagnosis on a family where it should fire | Brouwer's tables; to be confirmed |
| 5 | **Covering codes** K(n, 1) (fewest words covering every vector within distance 1) | Covering (minimisation) | No gap; orbit languages apply, but the objective is reversed | Tests whether the moves transfer from packing to covering | Published tables; to be confirmed |
| 6 | **No solution of x + y = 3z** in [1, N] | Integer linear, coefficient sum −1 | Scaling-only gap, quotient with preimage cut-back | A near relative of sum-free sets: a check, not a blind test | Exact values computed here |

**A suggested balanced choice:** one problem where a move should apply (1 or 6), one with a gap but no safe move (2 or 3), and one that changes the objective or the family (4 or 5). The choice is Daniel's.

## Methods and baselines (fixed before running)

- **Engine:** `moves.propose` on computed features, then run every available move, each with the budget below. Keep the incumbent across moves.
- **Direct search:** one generic branch-and-bound over the original problem (`hyper_escalation.search` with singleton orbits), plus the C local search where it applies.
- **Specialist baseline:** where one exists and can be run here, it is named in the frozen version. Otherwise its absence is recorded.
- **Equal cost:** the engine's total budget (all moves) equals direct search's budget. Report both a per-move breakdown and the total.

## Budgets and sizes (fill in at freezing)

- One cloud core, the stated time per problem instance, and three sizes per problem (small, medium, large), fixed at freezing.
- Fixed seeds. A cap applies to every method, and capped runs are reported as such.

## Measurements

For each problem, size and method, record:

- best value at budget;
- time to reach the reference value (or "not reached");
- the decision trace (features, gap, moves proposed or blocked, and why);
- certificates produced;
- total cost including failed moves.

For the ablation, record the same values with each core move disabled.

## Success, failure and stop rules

- **H1** passes if the decisions agree on every problem, or every disagreement is explained by a stated requirement.
- **H2** passes or fails as defined, per problem.
- **Stop rule** (like V65's two-loss rule): if escalated moves lose to direct search on every chosen problem at every size, record "move value not shown on blind problems". No new move is then added before a further frozen protocol.
- **Negative results are reported** in the claim ledger with the same prominence as positive ones.

## Code to be hashed at freezing

`moves.py`, `invariance_gap.py`, `general_escalation.py`, `hyper_escalation.py`, `exact_certificates.py`, `check_certificate.py`, and the baseline programs.

## Out of scope

- New mathematics claims: V78 tests transfer and decisions, not records.
- Qwen stays paused, and the human pilot stays with Daniel.
- The frozen implication experiment from the V76 handover is separate (V79).
