# V186 — autonomous solving program construction (G1)
2026-12-15. Daniel asked for the original general solver, not Qwen/G2,
and for a direct architectural attempt, not a small improvement.
**New experimental architecture; not a replacement or completion of G1.**
Branch psolver-v186-autonomous-programs; default and prior branches unchanged.

## Primary: 360 runs over 128 tasks
116 general evaluation tasks × 3 arms, plus 12 historical construction
contracts on the unchanged compatibility entry. Same nominal per-task
paid cap and six-second wall allowance in paired arms; V185 inherited
work is not comparably metered. No external watchdog, process exit
failure, wrong exact claim or replay error; V185 had 10 internal worker
timeouts. All 81 tests passed before and after. Primary results:
| Cohort | N | V185 correct / checked | V186 empty correct / checked | V186 learned correct / checked |
|---|---:|---:|---:|---:|
| historical exposed (training overlap) | 48 | 39 / 38 | 22 / 22 | 22 / 22 |
| additional historical | 32 | 25 / 25 | 9 / 9 | 9 / 9 |
| former V185 fresh general | 16 | 15 / 13 | 13 / 13 | 13 / 13 |
| V186 fresh transfer probes | 10 | 9 / 9 | 8 / 8 | 8 / 8 |
| V186 fresh breadth | 10 | 7 / 5 | 3 / 3 | 3 / 3 |
| Total | 116 | 95 / 90 | 55 / 55 | 55 / 55 |

V185 81.9% correct / 77.6% replay-checked; both new arms 47.4%
correct and checked. New VM has one paired gain, 41 paired losses
vs V185; no paired gain or loss vs identical empty catalogue. The gain
is fresh breadth 16: exact minimum 63 on four integers, 11 constructed
auxiliary slots, 15 eliminations, two complete calls, independently
exhaustively computed; empty VM also solves it. The learning itself
did not add coverage. Compatibility: 9/12 designs checked, same
as V185, unchanged solver. CPU summed general: empty 70.29s, learned
73.76s, V185 247.39s (coverage differs, not a speedup comparison).
Known paid units incl replay: empty 9,323,297; learned 9,349,328;
V185 9,743,972 excludes legacy paid work. For 55 paired solved tasks,
empty 1,973,887 vs learned 1,999,277 (+1.29%); learned cheaper in 5,
more expensive in 41, equal 9. No net efficiency improvement.

## Genuine transfer and exact adaptive representation
All 48 exposed training tasks were attempted without answers or catalogue;
22 verified (20 relation-program traces, 2 literal), 4,019,783 paid
solve+replay units, 25,819 additional promotion units; independently
re-executed and rebuilt all 388 distinct abstract fragments exactly.
No stored scalar answers or concrete variable IDs in macro bodies.
31 checked tasks execute a complete multi-instruction learned call
(15 training overlaps, 16 outside training); 163 complete calls,
410 committed instructions in those calls, 688 partial guarded calls.
Five of the completely new 20 tasks use complete calls. These are
abstract solving-program fragments, not 388 independent algorithms.
Example fresh transfer 01: count ternary sequences of length 45
with adjacent difference exactly 1. Encoded Cartesian volume
2,954,312,706,550,833,698,643. Exact answer 12,582,912;
3 complete calls, 36 eliminations within the calls, 15,692 paid
vs empty 18,057 (13.1% lower, both replay included). Independent
transfer recurrence confirms answer. V185 also solves it. Example fresh
transfer 05: 16 ternary symbols with sum 16 and unequal neighbors;
answer 19,944, 17 introduced variables, four complete calls, 13
reused instructions; 23,494 vs 23,277 paid (reuse not uniformly helpful).
Two successful learned repairs form exact slice quotients: historical
C1 34 -> 23 values and V185 new task 09 34 -> 30. They occur in empty
VM too, so this is representation repair evidence, not learning effect.
The other 688 partial calls show weak generalization of incidence guards.

## Why coverage regressed
61 unresolved in either new arm: 34 paid-cap compile failures, 13
paid-cap synthesis failures, 12 nonfinite-domain failures, two dynamic
unsupported/expected-static failures. Representation compiler builds
eagerly explicit relations; high-dimensional, global, and large integer
domains can overwhelm construction long before final proof. Some
dense-cost-triggered quotient scans spend work finding no compression
(e.g. former new_evaluate 07). The literal fallback only runs when
compile fails early with budget left. No universal real proof. The
retained supplied finite kernels, greedy construction preferences and
guard language still constrain the class of methods, despite removal
of explicit width/arity/depth limits. Typed scalar construction from
V185 is still a separate compatibility engine. Detailed limitations
in THEORY.md.

## Post-primary resource diagnostic (not primary performance)
Every 47 learned-arm paid-cap failure rerun with 4x nominal work cap,
same six-second wall allowance, unchanged engine and frozen catalogue,
selected without answers. 11 additional verified correct answers;
36 remain unresolved, no erroneous checked answer. Primary 55/116
would rise to 66/116 on this selective diagnostic, not a matched
solve-rate result. Extra work helps but does not close the gap;
time alone and resource cap alone are insufficient explanations.
No engine configuration or input revised from these results.

## Integrity
Source freeze 1116ce60c0044a45831a379c5d02d1b52daef44a.
Input + harness freeze 781b655aa77f9cf5bf91093c3e6bcc84ba475385.
Learning freeze 829983363c5cded1856b14c36d42d6f567ffe5b3.
Remote source+input subtree checked all 283 blob hashes exactly.
Training and primary source, inputs, harness, learning manifests
passed; post-primary manifests and 81 tests passed. Fresh 20 authored
after source freeze, independent references written after freeze and
computed after primary. Not independently blinded: author knows
architecture and historical cases. One post-primary scoring-script
metadata failure on an inherited construction certificate was
corrected without modifying experiment or solver; original
score_initial.py and score_initial_failure.log preserved. All primary
runs completed before scoring. Original references for historical
cohorts preserved. Development trials on exposed old inputs are
not primary. V185 control policy/knowledge unchanged.
No G2/Qwen work. No default promotion. Full historic repository
tools/verify.py not run; the archived experiment and shipped tests
are separately verified.

See THEORY.md, PROTOCOL.md, RESEARCH_HANDOFF.md, aggregates.json, outcomes.csv, budget_summary.json, training_summary.json. The full 905620-byte archive was locally extracted and all 2507 manifest entries verified. Publication of remaining opaque raw archive parts was blocked, so raw process/answer logs are not published on this branch. Readable results and corresponding reproducible source are published here.
