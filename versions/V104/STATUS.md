# V104 · work in progress (not frozen)

Development code only. Nothing here has been frozen or evaluated on held-out problems.

- `solver/psolve/`: the general solver (format, evaluation, small cases, description, build-on-failure, constraint
  learning from failed candidates, exact and local search, evidence report).
- `solver/dev_run.py`: track S development runner (scores against the development answers after each run).
- `encodings_S/`: literal track S encodings of the 31 development problems, written by Claude (charter §2b).
- `harness/`: the Qwen harness for Daniel's machine (`qwen_run.py`, `config.json`, `FORMAT_GUIDE.md`, three
  example encodings from the development suite, `score.py`). Tested only in dry-run mode so far.
