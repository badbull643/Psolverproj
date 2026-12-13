# V78 · Replay and reproduction

Read in this order: [report](V78_REPORT.md), [protocol](PROTOCOL.md), [deviations](DEVIATIONS.md), [claim ledger](CLAIM_LEDGER.tsv). Background: [move registry](MOVE_REGISTRY.md) and the [draft that preceded freezing](V78_PROTOCOL_DRAFT.md).

## Replay (standard library only, a few seconds)

    python replay.py

## Full reproduction (standard library only; about 20 minutes per pair, using two cores)

    python -B code/run_v78.py results_new gp costas
    python -B code/run_v78.py results_new no3 cover
    python -B code/analyze_v78.py results_new

Runs stop at 60 s time caps, so values and times can vary with machine speed. Fixed seeds are used throughout.

## Files

| Path | Contents |
|---|---|
| `code/` | The frozen code: `v78_engine.py`, `run_v78.py`, `moves.py`, `invariance_gap.py`. Also `analyze_v78.py`, written after freezing; see DEVIATIONS §1 |
| `results/runs_*.jsonl` | One record per run, including the engine's decision trace |
| `results/sets/` | The best answer of each run, as point indices |
| `results/V78_summary.csv` | The results table |
| `results/V78_verdicts.json` | Frozen-rule verdicts |
| `results/V78_verdicts_posthoc.json` | Verdicts with a 0.1 s timing tolerance |
| `results/log_*.txt` | Console logs |
