# V78 deviations log

Frozen: 2026-12-13T04:20:04Z. Entries below are changes made after freezing.

## 1 · Analysis script written after freezing (no engine change)

`code/analyze_v78.py` was written after the protocol was frozen, while the runs were in progress, and before reading the results. It implements the frozen H2 and H4 rules literally. The engine, runner, registry and gap routine are unchanged: `sha256sum -c PROTOCOL.sha256` passes.

## 2 · The frozen H2 and H4 rules have no timing tolerance (protocol flaw found after the runs)

The frozen rules compare time-to-reference exactly, so differences of 1 to 6 ms decide some verdicts:

- **H2, geometric progressions:** "pass" at N = 120 because 0.031 s < 0.032 s, although nothing beyond direct search was executable.
- **H2, covering:** "fail" because the engine's analysis step adds about 5 ms before direct search starts.
- **H4:** `count.size_witness` is "core" and `restrict.stabilizer` "family-specific" through 2 ms differences.

Both readings are reported. The **frozen** verdicts are in `results/V78_verdicts.json`. A **post hoc** reading, which treats timing differences under 0.1 s as ties, is in `results/V78_verdicts_posthoc.json`. Conclusions in the report use the post hoc reading and are labelled as such. Every case where the two readings differ is listed in the report. A future protocol should fix a tolerance in advance.

## 3 · H1 was pre-registered by the engine's author, not by Daniel

As stated in PROTOCOL.md, the user approved this when freezing.
