# Shape of a Problem · Master save point

**13 December 2026 · V79a complete (the two missing moves, tested blind) · stop rule in force · V79b implication experiment open**

Start with the [master handover](MASTER_HANDOVER.md), then the [V79a report](V79a/V79a_REPORT.md).

| What you need | Where to find it |
|---|---|
| Programme and standards | [Direction](RESEARCH_DIRECTION.md) (V77, V78 and V79a addenda at the end) and the [unchanged strategy guide](RESEARCH_STRATEGY_GUIDE.md) |
| V79a | [Report](V79a/V79a_REPORT.md), [frozen protocol](V79a/PROTOCOL.md), [deviations](V79a/DEVIATIONS.md), [claim ledger](V79a/CLAIM_LEDGER.tsv) |
| Previous history | `Archive/` holds the V78 master unchanged, which contains V77, and so on backwards |

## Verify

Use Python 3.10 or later. No third-party packages are needed.

~~~sh
python verify_save.py
python verify_save.py --replay
~~~

The replay checks that:

- the moves were unchanged between being frozen before the problems were chosen and the evaluation runs;
- all 63 saved answers are valid;
- the frozen verdicts recompute exactly;
- the stage attribution shows that neither new move ever improved the engine's best.
