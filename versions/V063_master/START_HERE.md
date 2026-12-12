# The Shape of a Problem
## Master save point · 12 December 2026 · V63 complete

**V64 has not started.** Read [Daniel’s active research direction](RESEARCH_DIRECTION.md) first. It sets priorities and replaces the earlier proposed roadmap. Keep the [original strategy guide](RESEARCH_STRATEGY_GUIDE.md) unchanged and use its compatible evaluation rules, including section 8. Earlier handovers are evidence records. Their proposals do not reactivate parked work.

The latest executable engine is V62. V63 was a manual transfer study. Qwen is paused after V52. The human pilot remains with the researcher.

### To continue in a new conversation

Attach this ZIP and paste the following request when ready.

> Continue Shape of a Problem from V63. Start with RESEARCH_DIRECTION.md, START_HERE.md and the unchanged RESEARCH_STRATEGY_GUIDE.md. Read the V53, V58 and V62 reports and claim ledgers, the V62 design, and the V63 handover. Begin V64 by grounding the theory and freezing the witness-driven engine trial. Confirm provisional placements, preserve negative findings and separate hypotheses from established results. Reserve held-out scoring for V65. Keep Qwen paused and leave the human pilot to me.

### Where to start

| Need | Open |
|---|---|
| Standing research priorities | [Unchanged strategy guide](RESEARCH_STRATEGY_GUIDE.md) |
| Latest conclusions, negative results and open questions | [V63 handover](Research/V63/CONTINUE_FROM_V63.md) · [Report](Research/V63/V63_RESEARCH_REPORT.md) · [Counting proof](Research/V63/COLLISION_ARGUMENT.md) |
| Executable engine | [V62 report](Research/V62/V62_RESEARCH_REPORT.md) · [Design](Research/V62/DESIGN.md) · [Solver](Research/V62/engine.py) · [Independent checker](Research/V62/verify.py) · [Replay](Research/V62/README.md) |
| Elementary operations and probability | [V53 grammar](Research/V53/V53_RESEARCH_REPORT.md) · [V61 learning experiment](Research/V61/V61_RESEARCH_REPORT.md) |
| Most recent Qwen run | [V52 results](Qwen/V52_Results/V52_DISCOVERY_RESULTS.md) · [Completed run handover](Qwen/V52_Results/CONTINUE_FROM_V52_RESULTS.md) |
| Interactive examples | [V62 invariants](Research/V62/V62_Invariant_Lab.html) · [V63 transfer](Research/V63/V63_Transfer_Lab.html) |
| Project history | [Index of 61 reports](INDEX.md) · [Original handover](Origins/MASTER_HANDOVER.md) · [V23 review](Origins/Shape_of_a_Problem_Consolidated_Review_V23.md) |
| Human experiment | [Original instructions](Origins/CONTINUE_FROM_V25.md) · [Participant problems](Origins/human_pilot/PARTICIPANT_PROBLEMS.md). The facilitator ZIP contains solutions. Keep it separate from participant materials. |

### V64 preparation questions

These are editorial questions for the freeze. No protocol or result has been committed.

1. **What failure is certified?** A [V53 automorphism](Research/V53/V53_RESEARCH_REPORT.md) can prevent a distinction, a [V58 closure](Reading/V58/V58_RESEARCH_REPORT.md) can exclude an answer pattern, and a [V62 signed cover](Research/V62/V62_RESEARCH_REPORT.md) can rule out additive modular refutations. Specify the task, allowed language, and exact implication in each case. A timeout is insufficient. The three examples come from different settings. An inclusion hierarchy would need proof.
2. **What must a stronger operation do?** Distinguish defeating one witness from settling the instance. A true exact cover is itself a signed cover. A signed cover alone cannot prove that a binary cover is impossible. Identify the separate evidence required to move beyond conditioning.
3. **What did the engine invent?** Separate the baseline that offers products from the test in which the grammar must construct them. Record which primitives, templates, labels and scores each method sees. Charge witness construction, failed attempts, arithmetic growth, checking and learning to the methods that use them.
4. **What counts as success or a stop?** Freeze the primary plain-search comparator, family weights, work units, caps, timeout penalties, ties, and common-subset reporting. The success comparison uses the 64-state delay. The stop comparison uses plain search. V62’s delay already resolved 72/72, so use fresh held families and publish ties if the control saturates again.
5. **How many trials are there?** A single cost loss cannot meet the two-consecutive-trial stop rule. If V65 must be able to trigger it, consider freezing two distinct trials in V64 with disjoint held families and unchanged scoring. Otherwise carry one loss forward. Specify this before seeing outcomes.

### Evidence that must travel with the project

- **V53.** Composing two anonymous actions and testing return recovered a condition later recognised as commutation. At 16 operations, type-conditioned ordering recovered 2,580 of 3,577 achievable distinctions against 1,502 for a pooled order. The advantage reversed at 64. Probability calibration was poor and conventional counting reached distinctions the grammar missed.
- **V61.** A hidden triple of individually uninformative clues reduced expected readings from 18 to 14 in a designed task. Conventional lookahead also succeeded. The portfolio lost the overall primary comparison, 16.790 versus 16.706. Matched confirmation tied.
- **V62.** Scrambled exact-cover sets were sufficient for the engine to derive modular impossibility certificates, including quadratic weights in a follow-up. The proof language and formalisation were supplied. The learned policy selected ordinary minimum-column search everywhere and resolved 64 of 72 held cases. A prespecified 64-state delay resolved all 72, with 49 covers and 23 refutations. Cheap search was stronger on the common subset. Signed solutions can defeat all additive modular tests. Preserve coefficient-growth failures and the [direction theorem](Research/V62/DIRECTIONS_THEOREM.md).
- **V63.** Three model-written submissions on IMO 2008 Day 1 survived internal comparison. Familiarity was possible. No autonomous solving, official grade or improvement in contest performance was established. After comparison, with the cofactor equation supplied, the modular search showed exactly why one restricted family could not improve a bound. Allowing other prime progressions escaped that limit. Direct enumeration beat the set-based implementation. The later determinant argument remains an internal derivation without a priority claim.
- **Qwen.** The five folders under Qwen contain completed results and supersede earlier pending notices. V52 compared syntax-only assistance with an additional token-level conflict mask. On the 16 unfiltered tables, validity rose from 7 to 10. Neither condition reached a shortest solution. Conventional greedy found a shortest solution on all 16. Keep targeted cases and stress cases separate. No neural advantage is established. V53–V63 have not been integrated into Qwen. No inference or grading is pending. Local model weights and the installed runtime are outside this package.

### Revision record

This revision updates the restart instructions and adds Daniel’s direction, with a restored version table and a text roadmap drawn from the supplied prose. The referenced embedded diagram (node/1fc95b7a-0e00) was unavailable. The earlier [restart note](START_HERE_BEFORE_DIRECTION.md) is retained for provenance. Its research plan has been superseded. The original archive, guide, reports, code and result files remain byte-identical. No new trial has run.

### Recovery and verification

Extract the outer ZIP into a short path. The files under Research and Qwen are complete checkpoint copies. Reading holds convenient document copies. Origins reproduces the original handover's contents through V25. Archive holds the unchanged V63 continuation with the entire inherited chain. For ordinary reading and current work no further unpacking is required.

From the extracted root, using standard Python 3.12 with assertions enabled, choose a command.

| Command | Effect |
|---|---|
| `python restore.py` | Verify every file listed in the outer SHA-256 manifest. |
| `python restore.py V32 V51_Proof` | Verify and recover named checkpoint ZIPs under Recovered. Use IDs from the index. |
| `python restore.py all` | Recover all 43 original checkpoint ZIPs since V25 plus the original master. Existing matching ZIPs are reused. |
| `python Research/V62/replay.py` | Rebuild and compare 25 deterministic engine outputs in a temporary directory. |
| `python Research/V63/replay.py` | Rebuild and compare 12 deterministic transfer outputs in a temporary directory. |

On Windows, replace `python` with `py -3.12` if appropriate. Run replay in a clean copy. Local timings vary. See [archive audit](CHAIN.json) for the hashes of the 43 consecutive archive links, their checkpoints and the original master. The unchanged guide has SHA-256 digest `b868ce2f2646830c5e9b537633d73d6d084d5b5b53c30a36ffca8f810cbdab8c`.

The records preserve the available research artifacts and a working summary of the discussion. They do not include a verbatim chat export, third-party papers linked in reports, or missing historical sources. Integrity checks establish file consistency. They cannot validate a mathematical proof or independently establish when a plan was fixed.
