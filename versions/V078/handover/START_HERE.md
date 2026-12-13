# Shape of a Problem · Master save point

**13 December 2026 · V78 complete (first frozen blind test of the move registry) · V79 implication experiment open**

Start with the [master handover](MASTER_HANDOVER.md), then the [V78 report](V78/V78_REPORT.md).

| What you need | Where to find it |
|---|---|
| Programme and research standards | [Direction](RESEARCH_DIRECTION.md) (V77 and V78 addenda at the end) and the [unchanged strategy guide](RESEARCH_STRATEGY_GUIDE.md) |
| V78 | [Report](V78/V78_REPORT.md), [frozen protocol](V78/PROTOCOL.md), [deviations](V78/DEVIATIONS.md), [claim ledger](V78/CLAIM_LEDGER.tsv), [move registry](V78/MOVE_REGISTRY.md) |
| Previous history | `Archive/` holds the V77 master unchanged. It contains the V76 master, and so on backwards. |

## Verify

Use Python 3.10 or later with assertions enabled. No third-party packages are needed.

~~~sh
python verify_save.py
python verify_save.py --replay
~~~

- **The first command** checks this manifest and the archived V77 master: its hash and its own manifest.
- **The second** also runs V78's replay. It checks that the frozen code is unchanged, re-verifies all 60 saved answers, recomputes the verdicts, and reruns the four routing decisions.
