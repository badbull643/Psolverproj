# Shape of a Problem · Master save point

**12 December 2026 · V76 complete, tensor geometry supplement complete, V77 open**

Start with the [master handover](MASTER_HANDOVER.md). For a quick demonstration, open the [question lab](Tensor_Geometry/Question_Lab.html) after extracting the ZIP. Pick a question and try both answers. The [V76 lab](V76/V76_Discovery_Lab.html) shows the earlier discovery problem.

| What you need | Where to find it |
|---|---|
| Programme and research standards | [Direction](RESEARCH_DIRECTION.md) and [unchanged strategy guide](RESEARCH_STRATEGY_GUIDE.md) |
| Latest experiment | [Tensor geometry review and results](Tensor_Geometry/Tensor_Geometry_Review.md) |
| V76 | [Report](V76/V76_RESEARCH_REPORT.md), [theorems](V76/V76_THEOREMS.md), [ledger](V76/CLAIM_LEDGER.tsv), [replay guide](V76/README.md) |
| Previous history | Archive contains the original V76 master, which contains the V75 master and its earlier archives. Follow the Archive folders backwards. |
| Original supplement | Archive also contains the unchanged tensor geometry study ZIP. Both working folders are available directly in this save point. |

## Verify and reproduce

Extract this ZIP to a short local path. From the extracted folder use Python 3.12 with assertions enabled. No third-party Python packages are required. Node is optional for the interactive logic checks.

~~~sh
python verify_save.py
python verify_save.py --replay
~~~

The first command checks the manifest and source archives through V74. The second adds independent replays of the V76 and supplement folders in temporary directories. Older experiments remain archived. Timings vary. The paper is linked from the review. The supplement contains our analysis, code, tables and interactive example.
