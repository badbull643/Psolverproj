# Shape of a Problem — constructive feedback pilot v2

A local, locked experiment for the same Ollama Qwen 2.5 7B model used in pilot 1. No external dependencies beyond Python 3.10+ and an already running Ollama instance. Extract all files into one new folder. Do not run from inside the ZIP.

## Run in this order

```sh
python feedback_v2.py selftest
python feedback_v2.py preflight
python feedback_v2.py solver
python feedback_v2.py run
```

Use `python3` if your system uses that command. `preflight` checks the exact full model digest from the uploaded pilot-1 log; do not silently pull a different model if the digest differs. The runner logs each completed generation to `v2_generations.jsonl`. It stops each arm for each task at first verified success (up to five calls). Up to 300 calls total. If the network or runtime stops, rerun `python feedback_v2.py run` in the same folder to resume from the last complete record. If a crash leaves a partial JSON line, keep the original file and remove only the incomplete trailing line from a copy before resuming. Do not run concurrent instances or change the model/settings. The runner checks the locked schedule, prompt text and verdicts on resume, and rejects model/runtime changes. Preflight here was blocked; offline tests are not model experiments.

At completion, it writes `v2_summary.json`. `python feedback_v2.py summary` replays and regenerates the summary from a completed log. Upload **v2_generations.jsonl**, **v2_summary.json**, and **solver_baseline_local.json**. The included `solver_baseline_local.json` is from the preparation runtime; running `solver` on your machine overwrites it with local timing, not new model results. The run itself does not expose the reference answer files to the model.

## Design

12 new synthetic instances, four modeling, four residue conjecture, two modular certificate and two Boolean certificate. Same families as pilot 1, not blind or independent selection. One paired task is the unit of analysis, not each repeated generation. All model arms have the same Qwen digest, temperature .7, top_p .9, 768 output tokens, 8192 context, five fixed seeds. Arm order is frozen and interleaved by round within each task. The optional reasoning field is allowed in all arms. No generated code is executed.

| Arm | Initial instructions | Next-attempt information |
|---|---|---|
| A | Plain | None |
| B | Plain | Last proposal + ordinary checker message |
| C | Improved encoding examples | None |
| D | Improved encoding examples | Last proposal + actionable mathematical constraints |
| F | Improved encoding examples | Last proposal + ordinary checker message |
| E | No model | Exact symbolic/reference solver |

F is an extra control not in the original five-arm proposal: without it, constructive feedback would be confounded with improved encoding. B is a conceptual replication on fresh cases, not an exact rerun of pilot 1 (different tasks, budget, history, and strengthened verifier). Each feedback arm has the same one-attempt history policy; D's information is intentionally richer and may cost more tokens. Model arms use equal maximum attempts and output ceilings, not equal total tokens or compute. All five arms stop after first valid answer. The runner logs actual reported input/output tokens, duration, load duration and checker time. This is not a token-matched amplification test.

## Locked analysis

Primary: D versus F paired task-level pass@5, report D-only wins, F-only wins, ties, both success rates and exact two-sided paired sign/McNemar test as descriptive evidence. Secondary: C-A (encoding), B-A (ordinary feedback with plain prompts), F-C (ordinary feedback with improved prompts), D-C (constructive feedback with improved prompts). Also report by slot, pass@1, error transitions and costs from raw logs in subsequent analysis. No post-hoc prompt edits or reruns until the primary run has been preserved. A floor or ceiling across conditions is inconclusive; 12 hand-authored synthetic tasks are not enough to establish general reasoning amplification. E shows the solver can already solve these structured tasks; it is a ceiling/context baseline, not a model arm. Any D benefit may reflect useful mathematical information supplied by the verifier rather than independent model discovery. A later study must test unfamiliar natural-language formalisation and tasks where the exact solver alone cannot deliver the requested result.

## What the checkers prove

- Models: exact successor relation at every concrete Boolean state, including unreachable states.
- Residues: exact minimum reachable number per class, with a reachable modulus. Dijkstra gives shortest-path minima; adding the modulus proves sufficiency for all larger targets in that class. No fixed 0..160 cutoff.
- Modular certificates: integer row annihilates every move modulo q and separates endpoints; q limited to 2..32 as declared in prompts.
- Boolean certificates: exhaustive conservation over all transitions plus endpoint separation. Solver uses GF(2) elimination over all Boolean monomial masks.

The implementation does not claim novel invariant synthesis. Constructive feedback converts a failing constraint into an actionable condition: required guard and XOR, congruence or threshold inequality, modular equations, or parity of selected monomial masks. It sometimes reveals a necessary term directly. It never intentionally supplies a complete reference JSON answer. Feedback still uses domain-specific reference computations, so its cost and information must be credited to the engine.

## Files

- `feedback_v2.py`, `protocol.json`, `test_v2.py`, `LOCK.sha256`: immutable runner, full task definitions, schedule and offline tests.
- `selftest.log`: actual offline tests; fixture log rows are artificial and only exercised replay, not model results.
- `pilot1_replay.json`: replay summary of the uploaded original negative result, source hash included.
- `solver_baseline_local.json`: actual reference solver results from preparation environment.
- `preflight.log`: local model availability check in preparation environment.
- `RESEARCH_REPORT.md`: mathematical and experimental rationale.

This pilot is separate from original ISL N224. No language-model inference occurred in preparing it.
