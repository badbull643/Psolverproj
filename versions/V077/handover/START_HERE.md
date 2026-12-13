# Shape of a Problem · Master save point

**13 December 2026 · V77 (exploratory) complete · frozen implication experiment still open**

Start with the [master handover](MASTER_HANDOVER.md), then the [V77 report](V77/V77_REPORT.md).

| What you need | Where to find it |
|---|---|
| Programme and research standards | [Direction](RESEARCH_DIRECTION.md) (V77 addendum at the end) and the [unchanged strategy guide](RESEARCH_STRATEGY_GUIDE.md) |
| V77 | [Report](V77/V77_REPORT.md), [claim ledger](V77/CLAIM_LEDGER.tsv), [moves and witnesses](V77/MOVES_AND_WITNESSES.md), [notes](V77/notes/), [replay guide](V77/README.md) |
| Previous history | `Archive/` contains the V76 master (with the tensor-geometry supplement) unchanged. That master contains V75 and earlier. Follow the Archive folders backwards. |

## Verify and reproduce

Extract the ZIP to a short local path and use Python 3.10 or later with assertions enabled. Verification needs no third-party packages.

~~~sh
python verify_save.py
python verify_save.py --replay
~~~

- **The first command** checks this save point's manifest and the archived V76 master's hash and internal manifest.
- **The second** also runs V77's standard-library replay, which re-checks every reported set, every certificate, the witnesses and the rule decisions.
- **Full reruns** of the searches need NumPy, SciPy, CVXPY and a C compiler. See the [V77 replay guide](V77/README.md).
