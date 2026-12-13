# Shape of a Problem · Master save point for a new chat

**13 December 2026 · after V103 and the BMO1 2026/27 olympiad test**

Start with [NEW_CHAT_HANDOVER.md](NEW_CHAT_HANDOVER.md). It explains the project, where it stands, why the next step is one general engine, and gives an opening message to paste into a new chat. Then read the [unchanged strategy guide](RESEARCH_STRATEGY_GUIDE.md).

| What | Where |
|---|---|
| Latest results and every earlier version | `Archive/Shape_of_a_Problem_V103_Master.zip` (archives V102, and so on back to V76) |
| Current code of the three engines | `Code/` |
| Olympiad test | `Olympiad_Test/` |

    python verify_save.py            # manifest, archive and engine fingerprints
    python verify_save.py --replay   # also re-checks the olympiad results (standard library, under a minute)
    python verify_save.py --deep     # also unzips the V103 master and runs its own replay (several minutes)
