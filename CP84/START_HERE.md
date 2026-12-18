# Run PSolver CP84

Use Python 3.11 or newer with the standard library. From the CP84 directory run

```sh
export PYTHONPATH=full_engine
python -m unittest test_cp84
python cp84_run.py --audit --out campaign84.json
```

The second command after export runs all 67 prefixes together. It stops when no eligible work remains. The audit checks models through index 80. On the supplied integrated archive you can inspect the recorded run immediately with

```sh
python cp84_run.py --resume evidence84/all.json --steps 0 --audit --out inspected.json
```

## Continue a campaign

```sh
python cp84_run.py --steps 100 --out partial.json
python cp84_run.py --resume partial.json --out finished.json --audit
```

To use your own observations, give --input a JSON array of arrays. Each inner array contains at least six ordered integers, starting from the first observed value. An input file on its own starts a custom campaign. Combining --resume and --input adds work to an existing campaign. Reserve --audit for the built-in set. Use trusted checkpoint files. Every 50 actions and on completion, the destination is replaced with a new snapshot.

```sh
printf '[[2,1,3,4,7,11,18,29]]' > example.json
python cp84_run.py --input example.json --out custom.json
```

To forecast with a saved model, use its zero-based task index.

```python
import json
from psolve.b_streams import Streams, O, U, run
s = Streams.load(json.load(open('custom.json')))
if 0 in s.models:
    meter = U.Meter(10**7)
    arena = O.Arena(meter)
    print(run(arena, meter, arena.unpack(s.models[0]), 15))
```

## Reproduce the controlled studies

These commands write or replace files in evidence84. The public source release regenerates them. The integrated archive includes a copy.

```sh
export PYTHONPATH=full_engine
python cp84_experiment.py
python verify_cp84.py
python cp84_long.py
python cp84_streams.py
python cp84_run.py --audit --out evidence84/all.json
```

To audit the archived controls without rerunning search, run

```sh
python verify_cp84.py
python -c 'import cp84_long, cp84_streams; cp84_long.verify(); cp84_streams.verify()'
```

The first report contains the cold controls, training snapshots and transfer records. The long report records larger budgets and continued learning. The streams report isolates the exploratory extension. The all.json campaign is an independent joint run from zero. Its task order is HISTORY, TRANSFER, EXTRA. Every event stores task index, family, level or parent index, outcome, work, library size before and library size after. Verification checks predictions and selected ledger invariants. Rerun search to reproduce failures and resource counts.

The learner lives in full_engine/psolve/b_campaign.py and b_streams.py. cp84_worlds.py and cp84_streams.py contain the evaluation tasks. In the integrated archive, CP83 documents and manifest have a CP83_ prefix.
