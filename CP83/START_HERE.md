# Running CP83

Use Python 3.11 or newer with the standard library. From the CP83 directory run

```sh
export PYTHONPATH=full_engine
python -m unittest test_cp83
python cp83_experiment.py
python verify_cp83.py
```

The experiment writes or replaces generated files in `evidence83/`. The integrated archive already contains those files. Run the verifier first to check the supplied evidence. The source release on GitHub regenerates it. The verifier checks recorded successes, identities and totals. To reproduce failures and search costs, rerun the experiment and compare the entire output directory against a saved copy.

In report.json, full uses learned procedures and ranking. directed adds follow-ups. directed4 gives earlier directed snapshots a larger exam budget. no_schema disables applying generalized templates. once permits only single transforms. fixed uses stored procedures in insertion order. guided and narrow use two candidates with learned and fixed rankings respectively. beam uses four candidates. exhaustive enumerates compositions breadth first until the budget runs out.

## Resume from a snapshot

```python
import json
from cp83_experiment import OUT, fresh
from psolve.b_language import execute

s = fresh(json.loads((OUT / '183-directed-5.json').read_text()))
p = s.solve([i**3 for i in range(9)], mode='directed', learn=True)
if p:
    print(execute(s.a, s.m, p, 13))
s.investigate()
s.theorize()
s.generation += 1
with open('continued.json', 'w') as f:
    json.dump(s.save(), f)
```

Use trusted snapshots only. Keep evaluation observations separate from training. The code for the learner is in full_engine/psolve/b_language.py. The harness and mathematical constructors are in cp83_experiment.py and cp83_worlds.py. The archive preserves CP82's original entry documents and manifest with a CP82_ prefix.
