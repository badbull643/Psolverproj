# The Shape of a Problem
## Master save point · 12 December 2026 · V63 complete

**Resume at V64.** The last executable discovery engine is V62. V63 is a separate manual transfer study. The most recent live Qwen experiment is V52. The human pilot is prepared and remains with the researcher. This save point closes V63 without starting another experiment.

### To continue in a new conversation

Attach this complete ZIP and paste the following request.

> Continue my Shape of a Problem research from this save point. Read START_HERE.md, the unchanged RESEARCH_STRATEGY_GUIDE.md, Research/V63/CONTINUE_FROM_V63.md, the V63 report and the V62 report and design. Begin V64 by testing whether evidence from early failed searches helps the engine decide when to change representation. Give it the problem and legal operations only. Preserve the negative results, compare against strong conventional methods, account for all work and save reproducible proofs and checkpoints. Keep the Qwen evidence separate. I will conduct the human experiment myself.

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

### The idea under investigation

A solution must preserve certain distinctions or produce particular evidence. Break those obligations into smaller ones. If two cases still look identical to the available operations, yet require incompatible answers, use that conflict to specify what a new object must distinguish. Try constructing it by combining, restricting, composing, reversing, grouping or cancelling existing information. Use probability to prioritise candidates and independently verify the result. Measure whether the work saved pays for the discovery.

A failed search alone does **not** prove that the representation is inadequate. A verified obstruction to a whole class of operations is stronger evidence. Testing how to act on weaker, partial evidence is the next open problem.

### Evidence that must travel with the project

- **V53.** Composing two anonymous actions and testing return recovered a condition later recognised as commutation. At 16 operations, type-conditioned ordering recovered 2,580 of 3,577 achievable distinctions against 1,502 for a pooled order. The advantage reversed at 64. Probability calibration was poor and conventional counting reached distinctions the grammar missed.
- **V61.** A hidden triple of individually uninformative clues reduced expected readings from 18 to 14 in a designed task. Conventional lookahead also succeeded. The portfolio lost the overall primary comparison, 16.790 versus 16.706. Matched confirmation tied.
- **V62.** Scrambled exact-cover sets were sufficient for the engine to derive modular impossibility certificates, including quadratic weights in a follow-up. The proof language and formalisation were supplied. The learned policy selected ordinary minimum-column search everywhere and resolved 64 of 72 held cases. A prespecified 64-state delay resolved all 72, with 49 covers and 23 refutations. Cheap search was stronger on the common subset. Signed solutions can defeat all additive modular tests. Preserve coefficient-growth failures and the [direction theorem](Research/V62/DIRECTIONS_THEOREM.md).
- **V63.** Three model-written submissions on IMO 2008 Day 1 survived internal comparison. Familiarity was possible. No autonomous solving, official grade or improvement in contest performance was established. After comparison, with the cofactor equation supplied, the modular search showed exactly why one restricted family could not improve a bound. Allowing other prime progressions escaped that limit. Direct enumeration beat the set-based implementation. The later determinant argument remains an internal derivation without a priority claim.
- **Qwen.** The five folders under Qwen contain completed results and supersede earlier pending notices. V52 compared syntax-only assistance with an additional token-level conflict mask. On the 16 unfiltered tables, validity rose from 7 to 10. Neither condition reached a shortest solution. Conventional greedy found a shortest solution on all 16. Keep targeted cases and stress cases separate. No neural advantage is established. V53–V63 have not been integrated into Qwen. No inference or grading is pending. Local model weights and the installed runtime are outside this package.

### Proposed next work, subject to the evidence

For V64, compare decisions made after a short search with ordinary minimum-column search, conventional presolve, the frozen 64-state delay, immediate and repeated modular tests, and conditional proofs. Withhold new structures, including impossible cases that permit signed covers. Keep labels, family names and winning routes out of inference. Freeze the comparison before scoring. Preserve raw evidence, proofs and failures. Charge for training, observation, search, rejected ideas, coefficient growth, checking and timeouts. Compare common solved cases as well as penalised totals.

The tentative sequence after that is to derive properties of missing objects, construct candidates, test unfamiliar problems and evaluate probability against full discovery cost. Plan another mixed manual transfer around V66–68. Revisit Qwen once there is a checkable interface and evidence for a useful intervention. These milestones are proposals. The [open-question list](Research/V63/CONTINUE_FROM_V63.md) remains in force, including pending N155 and the unavailable complete N176.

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
