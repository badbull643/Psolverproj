# CP86 | Mid-search allocation and sharing

**Keep shared intermediate work for further study. Retire this live scheduling
rule from active development.** The new rule missed its primary target.
Alternating two search orders with one shared bank did better on both budgets
in aggregate across the three follow-up panels. Earlier engines are unchanged.

[Primary freeze](https://github.com/badbull643/Psolverproj/commit/4a4aa824bd7f9a3c054b3bb683da79f9aa86c41f)
· [Protocol](PROTOCOL.md) · [Scores](summary.txt) · [Traces](records.jsonl)
· [Follow-up design](FOLLOWUP.md) · [Follow-up scores](followup.txt)
· [Capability decisions](features.tsv)

## What changed

A search can stop partway through an expansion, retain its operand position
and outstanding priority charge, then resume in another slot. With separate
banks the two orders cannot use each other's results. With sharing, both
queues see the same expressions, each expansion is claimed once and new
results from either order can become operands of the other. Priority scores
are charged even for expressions discovered in FIFO slots.

The engine chose a small executable B rule using 128 previously exposed
training tasks. At 2,880 it chose the shared route whose previous slot added
fewer new expressions, switching on ties. The fixed tape used the most
frequent winning rule action at each slot on training tasks. Neither uses
test outcomes to update the rule. The live rule charged 2,667 decision
units, changed routes 215 times and returned to a previously suspended order
24 times across the main 192 tasks. Its eight different full schedules
reached exactly the same set of solved tasks as the training tape.
Training the shared rule consumed 1,080,723 work units at that cap.

## Primary comparison

Number of solved four-input functions out of 192 fresh targets. Parentheses
give total request work including decisions, excluding training.

| Method | 720 units | 2,880 units |
|---|---:|---:|
| FIFO alone | 14 (133,337) | 40 (481,612) |
| Priority alone | 13 (133,567) | 40 (483,518) |
| Equal halves | 15 (134,056) | 52 (476,622) |
| Alternate, separate | 15 (134,866) | 52 (476,262) |
| Live, separate | 15 (134,791) | 50 (478,103) |
| Alternate, shared | 27 (129,325) | 64 (454,339) |
| Training tape, shared | 24 (128,647) | 58 (447,021) |
| Live, shared | 22 (129,131) | 58 (447,276) |

The live shared program lost to shared alternation and tied the shared
tape at higher cost. Shared alternation gained 33 and lost 21 against
separate alternation at 2,880. Because it changes queue ownership,
available operands and scoring cost together, that effect belongs to the
combined mechanism. The older solo controls keep their original behaviour
at a cap boundary. The matched alternation comparison uses the same new
resumable runtime on both sides.

## A trace worth retaining

For target 61616, FIFO used 360 units to build intermediate tables including
20303 and 4095. Priority took over and combined those exact results with a
NAND after another 188 units. The independent scalar interpreter checked all
16 output bits. Neither solo order, the equal half split nor separate
alternation reached the target within 2,880 units. This specific illustration
was selected after seeing the results and is now a [regression test](test_result.py).

## Follow-up on 576 additional tasks

The decision to examine shared alternation came after the primary run.
The follow-up was frozen at local commit 891e80f and published in
[135a7d5](https://github.com/badbull643/Psolverproj/commit/135a7d5b10f51769fee1ff0bcd0fa40dc30e454a).
All three panels exclude earlier targets. There was no refitting.

| Cap | Separate alternation | Shared alternation | Shared live | Shared training tape |
|---|---:|---:|---:|---:|
| 720 | 39 | 43 | 34 | 39 |
| 2,880 | 117 | 175 | 146 | 146 |

At 2,880 shared alternation won on every panel (64 vs 38, 60 vs 41,
51 vs 38). It spent 1,397,024 units against 1,475,652 for separate
alternation. It gained 103 tasks and lost 45. Of its 175 solutions, 161
contained work from both orders. It solved 90 tasks missed by both full-cap
solo orders and missed 69 tasks at least one solo order solved.
At 720 the benefit was weaker, with a loss on one panel and net gains of
four across all three. Mixed ancestry does not prove that both routes
were necessary. No strategy dominated on every task.

## Reproduction and limits

Run `python3 CP86/allocation/verify_allocation.py` from the repository root
using Python 3.12. The five tests check interrupted work, handoff and
budget behaviour. The command regenerates the primary traces, scalar checks
and follow-up summaries without rewriting them. The earlier CP86/value
suite is separately reproducible. Historical code need not be reactivated
to test this mechanism.

Daniel requested mid-search redirection and permission to drop ineffective
ideas. Codex supplied the search mechanisms, policy vocabulary, benchmarks,
charges and tests. The engine selected rules and generated the programs.
No Qwen. Work counts are proxies. All panels share a synthetic distribution
and the same tasks are repeated across budgets. The whole upstream Git zip
archive checker was unavailable in the partial checkout.

## NOT IMPLEMENTED

No automatic allocation in the CP85 integer engine, autonomous invention
of the scheduler, persistent disk resume, separate attribution of the
effects of deduplication and operand sharing, proof of generality, or
production promotion. No requirement to rebuild the failed live rule.
