# V111 · cost-aware time allocation, decided by the engine itself (not frozen)

**14 December 2026 · Claude.** Built at Daniel's request, from the notes on cost:
- RESEARCH_DIRECTION: full cost accounting;
- V76: bookkeeping can eat the saving;
- V77: compare escalations with plain search at equal cost;
- V78: operations carry costs;
- V94: payoff-based sharing;
- V20: certified switching;
- Strand A: the cost theorem.

Daniel's addition: the allocation is an optimisation problem that the engine solves itself, in a separate process.

## What replaced the fixed schedule (`psolve/scheduler.py`, `run.py`)
- **Resumable tasks:**
  - direct evaluation: the first run measures the checking rate; later runs get the predicted cost as one block;
  - one small-case task per constant and mode, which adds one case at a time and caps each case at the slice it is
    given (the cap adapts to measured cost);
  - witness naming;
  - the full-size stage.

  Time a task does not use goes back to the pool. What is left at the end goes to discovery.
- **One scale of value:** the evidence level of the best answer (none 0 to exhaustive 5), plus small progress signals
  (a new small case, a new partial answer). Discovery is a separate column with its own share (3–12 %, from its own
  record).
- **Cost models from the engine's measurements:**
  - direct: objects left divided by the measured checking rate;
  - small cases: a geometric fit to the measured times, where a timeout counts as a lower bound;
  - witness naming: the measured cost of the same small sizes.
- **The cost theorem** (`COST_THEOREM.md`, proved in the engine's description language): a certificate that no
  relation with at most p pieces fits means the next description needs at least (p + 1) + s + h small cases. Combined
  with the fitted cost per case, that bounds the cost of the next step up. It sets each small-case task's target, and
  a task predicted unable to pay in the time left gets no time.
- **The engine solves its own allocation problem.** "Maximise the sum of the expected gains g_i(k_i), with
  sum k_i ≤ K slices" is written as a term and solved exhaustively by the engine's own evaluator, in a separate
  process (the planner). It is re-solved as measurements arrive.
  - Execution order: tasks that pay only at a threshold run first; anytime tasks absorb what is left.
  - When the planner is late, the V94 rule picks the slice: normalised rates, exploration bonus 0.15, a 3% chance
    after 3 tries with no gain, and only tasks predicted able to pay.
- **V20 switching (estimated):** an escalation is weighted down when the plain route is predicted to finish in the
  time left.
- **V77 control arms:**
  - each escalation that ran is compared with the plain route at the end, and its record is kept;
  - the planner is compared with the V94 rule (evidence per second, with the planner's CPU time charged to it).
- **Amortised library:** named procedures carry the cost of obtaining and checking them and the time saved per reuse.
  Reuse is ranked by net value.
- **Ordering by score for the outer search (K2's gap):** a minimum over unbounded integer tuples is searched
  best-first in increasing score. This is exact if the score never decreases when a coordinate grows (checked on 300
  samples, and labelled).

## Test (short, 60 s each: the 18 problems from V110 plus K1 and K2, both development problems now)
- **19/20.** K1 is still missed (expected: it needs a structural idea).
- **K2 is now solved:** 3500, exact-structure, after visiting about 6.1 million tuples in score order.
- **Fixed during the test:**
  - the fallback rule drew a new random choice per comparison, which could crash a run (O01, O13);
  - a small case could run far past its slice (C09);
  - direct evaluation restarted too often and lost O03's exhaustive evidence. It now gets its predicted cost as one
    block, and O03 is exhaustive again.

  After the fixes, the 20 were rerun (19/20), and O03, O13, O07 and C09 were rechecked.
- **Most runs now use their whole budget.** Time left over goes to discovery instead of being idle.

## Limits
- **Fitted estimates:** gain probabilities come from small records, and costs come from fits. Every decision built on
  them is labelled estimated.
- **The planner's own control arm has few data points yet.** Too few runs to say whether it beats the V94 rule.
- **Restarts:** the full-size stage still restarts when it is given a second block.
