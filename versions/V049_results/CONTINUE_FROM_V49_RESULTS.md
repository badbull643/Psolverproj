# Continue from V49 results

Read [research guide](RESEARCH_STRATEGY_GUIDE.md) and V49_PILOT_RESULTS.md. The original V49 archive is nested unchanged. Its pre-run status and P4 table are superseded here. The user completed a real local run and step 04. No need to repeat the run. The frozen internal grades gave 0 minimal, 0 conventional and 1 structural on P2. Both full assisted prompts contained tight disjoint lower bounds on all six. Thirteen outputs hit the limit.

V50 should focus on the Qwen tool and checkable intermediate reasoning as described in the results. Keep V49 locked. The updated V7-path launchers are included. For replay extract the results checkpoint and run python analyse_run.py from that folder under Python 3.12 with assertions on. Compare with analysis.log. Columns are passes, length stops, input and output tokens, model, setup, build and tokenisation nanoseconds. The six task lines follow the report table. This rechecks the arithmetic and joins, not the human judgment of prose.

Preserve historical negatives, the earlier open questions and independent N155 requirements in the V49 handover. The human study stays with the user. Last mixed transfer V46, next around V50–51. Keep it outside the Qwen holdout.
