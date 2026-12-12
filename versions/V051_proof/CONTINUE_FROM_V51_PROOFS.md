# Continue from the completed V51 proof run

Read [the unchanged research strategy guide](RESEARCH_STRATEGY_GUIDE.md), [the proof results](V51_PROOF_RESULTS.md), and the earlier token results and V51 research report in the nested continuation. V51 steps 01–05 are complete. Keep the raw inputs and grades untouched. The user means the Qwen engine. The human experiment is separate and remains with the user.

## Current state

V51 step 03 used fresh F systems and S controls. All 42 attempts replayed. On F, strict mathematical priority with model tie-breaking produced 11/12, equal to the symbolic controller. Weighted D got 8, C got 7, and purely local guidance got 6. No tie choice could change success here. S was 0/2 before repair. All methods closed both sets after repair. Conventional elimination was faster. No neural improvement over the best symbolic method has been established.

V51 step 04 used 12 older V50 questions. Frozen internal blind grading gave one unaided success P2, one symbolic-assisted success P6, zero each with row reduction, hybrid and repaired notes. The 51 distinct responses expand to 60 entries because nine repaired and hybrid prompts were the same. The three changed assignments led to zero complete gains or losses. Both symbolic and repaired inputs specified exactly the same assignments and valid proof choices for all tasks, though the row choices or ordering differed. Exact presentation from supplied certificates worked after grading. Count that separately. No controlled result establishes the reason Qwen failed. Preserve the negative results and timing limits.

## Suggested next question for V52

Which mathematical choices benefit from model involvement once reliable operations are delegated to exact code? First separate verification, arithmetic, selection and presentation. A renderer can check and verbalise selected evidence. It cannot replace the test of discovery. Use the pilot to design an experiment with real choices among consequences of the input. Avoid supplying the winning grouping in the discovery condition. Evaluate the best and worst attainable outcome under the permitted choices before spending inference. Retain an unselected cohort and separate any targeted stress cases. Use conventional elimination, competitive symbolic selection, random and tie controls, fixed budgets, full cost accounting, and held-out evaluation. Test transfer beyond preformalised parity constraints. If representation alone is tested, evaluate the same references with and without their computed sums. Preserve blind proof grading, fresh cohorts, unsupported cases and locked plans.

The last mixed transfer was V51, IMO 2010 Day 1. Revisit around V54–56. Keep the earlier V47 hypotheses, equal-two-visit separation, fixed-three-row relative slack, earlier corrections, positive-upper-slack conjecture, transport, N163E/N177, N181, N155/N224, unavailable complete N176, cone interfaces, approximation and general amplification. N155 remains pending. Earlier V3–V5 token experiments and V49–V50 negatives remain in the history.

## Reproduction

Extract the proof checkpoint and run python reproduce.py with Python 3.12 and assertions enabled. No model or network is needed. The script checks both source archives and the Windows kit, replays arithmetic, verifies the original anonymous material and method identities, reconstructs all 60 entries and checks every saved output. It cannot reproduce subjective grading independently. Only the final rendering time varies.

- unique.csv has one line per actual request. In paired.csv, shared rows refer to the same generation. Treat vectors and IDs as strings.
- In comparisons.csv the complete outcome is the frozen grade. The found outcome is the secondary explicit-vector diagnostic. In unique.csv a blank certificate field means that no candidate and mask list was provided.
- V51_Blind_Grading_Checkpoint.zip includes the anonymous responses, notes, original grades and arithmetic audit. PROOF_RESULTS_V51.zip is the unchanged user submission. The continuation embeds Shape_V51_Results_Continuation.zip unchanged, including the previous research and token experiments.
