# Shape of a Problem · V51

Read [the unchanged strategy guide](RESEARCH_STRATEGY_GUIDE.md), then [the current handover](CONTINUE_FROM_V51.md) and [the report](V51_RESEARCH_REPORT.md).

For the Windows experiment, extract Shape_Qwen_V51_Windows.zip into a new directory and follow START_HERE.md. The archive includes the original V50 token ZIP. Keep that inner file compressed. Python 3.12 with the V50 environment is the reference for live inference. No weights are included.

For research reproduction run `python replay.py` from this checkpoint. Standard library only. Leave assertions enabled. The reproduction uses a temporary directory and leaves the preserved results untouched. Baseline timings are from the initial run. The SHA-256 files check integrity and are not signatures or external timestamps.

| Files | Role |
|---|---|
| PLAN.md, PLAN.sha256 | Original protocol, task generator, live systems and historical input digests |
| benchmark.py, .json, .log | Per-instance assignments, proof trees, timings and group totals for P, N, F, S and Z |
| ties.py, .json, .log | Exhaustive T draft enumeration on the live and historical sets |
| sensitivity.py, .json, .log | Exploratory exhaustive T test on Z, using independence of the mask choices |
| TRANSFER_PLAN, TRANSFER_ATTEMPTS, TRANSFER_REVIEW | Separate manual olympiad transfer exercise, freeze digests and later comparison |
| replay.py, replay.log | Offline checks of the distributed package |
| CLAIM_LEDGER.tsv | Status and limits of findings |

The full continuation adds Shape_V50_Results_Continuation.zip unchanged. It contains the historical results, prior versions and earlier handovers. The standalone checkpoint reproduces the current phase without unpacking the full chain.
