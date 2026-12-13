# V79a · Replay and reproduction

Read in this order: [report](V79a_REPORT.md), [protocol](PROTOCOL.md), [deviations](DEVIATIONS.md), [claim ledger](CLAIM_LEDGER.tsv).

    python replay.py                                       # standard library, seconds
    python -B code/run_v79.py new sidon2d code4            # full rerun, about 27 min
    python -B code/run_v79.py new corner msidon            # about 34 min
    python -B code/analyze_v79.py new

- `MOVES_FROZEN.sha256` records the move code **before** the problems were chosen.
- `PROTOCOL.sha256` records everything at freezing.
- `explore/` holds the exploratory Costas construct-then-repair trial, which is not part of the frozen test.
