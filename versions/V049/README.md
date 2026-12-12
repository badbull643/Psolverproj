# V49 replay

Start with CONTINUE_FROM_V49.md and V49_RESEARCH_REPORT.md. For the user-facing Windows pilot extract Shape_Qwen_V49_Windows.zip and open START_HERE.md. The original V7 results ZIP is kept intact. Do not run new experiments inside the historical results folder.

On Python 3.12 with assertions enabled run python retrospective.py in the checkpoint folder to replay V7. It verifies the original archive, extracts into a temporary directory, calls the historical audit and writes replay_results.json. Run from a copy to preserve the recorded timings. replay.log columns are method, first success count, eventual success count, V7 search units, current search milliseconds and prior ranking milliseconds. Zero for index and gain is unmeasured.

For the new kit run python qwen49.py audit and python test_kit.py from its extracted directory. audit.log records a single offline run. See PLAN.md for design and LOCK.json for code, task, configuration and prompt fingerprints. No live outputs are included.
