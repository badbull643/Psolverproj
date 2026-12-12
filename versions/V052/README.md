# Shape of a Problem · V52

Begin with [the unchanged research guide](RESEARCH_STRATEGY_GUIDE.md) and [handover](CONTINUE_FROM_V52.md). The full continuation contains the complete V51 proof continuation unchanged. The V52 checkpoint reproduces this stage independently.

For the local pilot, extract Shape_Qwen_V52_Windows.zip to a fresh folder and read START_HERE.md. The three main launchers are followed by an optional exploratory stress run. No model is included.

For offline replay, extract this checkpoint and run `python replay.py` with Python 3.12, assertions enabled, standard library only. The program unpacks the kit in a temporary directory and validates the design hashes, offline wiring, schedules and raw results apart from timing. Allow around 15 seconds on a comparable machine. Hashes document local integrity, without trusted timestamping.

- PLAN.md, PLAN.sha256 and IMPLEMENTATION.sha256 record the study design, generator and pre-replication implementation. FOLLOWUP.md and FOLLOWUP.sha256 identify the later extension and additional code. The optional stress set was chosen after both batches.
- RESEARCH_AUDIT.md and SOURCE_REPORTS.tsv map the 23 earlier reports. The report files remain in the inherited archives.
- 520026.jsonl and 520048.jsonl contain all development and replication records respectively, including the inputs, masks of acceptable labels, chosen operations, decoders, search counts and failed policy attempts. One object per line. Generation order determines IDs within each seed. In the log, 99 is a sentinel for an unresolved length above the two-signal cap. No such sentinel is a measured cost.
- bench.py runs the primary batches. Each output file is overwritten when explicitly rerunning that script, so use replay.py for non-destructive checks. analysis.py, extension.json and extension.log hold the later sensitivity analysis and local operation synthesis. Cost fields are in nanoseconds in the raw files. A direct scalar checker independently matches the optimal lengths.
- Read [the research report](V52_RESEARCH_REPORT.md) for the interpretation and [claim ledger](CLAIM_LEDGER.tsv) for limitations. Python source for inference, scoring, conventional controls and verification is inside the Windows ZIP.
