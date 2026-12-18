# Reproduce CP85

Use Python 3.11 or newer, standard library only. Run from this directory. The public release includes the B runtime and mathematical constructors. The integrated archive also includes older checkpoints and the recorded evidence.

## Check the archived evidence

```sh
export PYTHONPATH=full_engine
python -m unittest test_cp85
python verify_cp85.py
python -c 'import cp85_fresh, cp85_long, cp85_lift, cp85_finish; cp85_fresh.verify(); cp85_long.verify(); cp85_lift.verify(); cp85_finish.verify()'
```

The verifier compiles stored programs to a separate stack evaluator. It checks finite predictions, selected search invariants and reported scores. To reproduce costs and misses, run the experiments as well.

## Generate the evidence from scratch

These commands replace generated files in evidence85. The controlled experiments and the longer campaign can take several minutes.

```sh
export PYTHONPATH=full_engine
python -m unittest test_cp85
python cp85_experiment.py
python verify_cp85.py
python cp85_revision.py
python cp85_fresh.py
python cp85_long.py
python cp85_lift.py
python cp85_finish.py
```

The numbered snapshots contain the three original lineages. report.json contains the initial transfer and controls. revision.json records the candidate schedules, chosen schedules and repeat exam. fresh.json holds the separate follow-up. long.json is the archive continuation. lift.json contains the two program-reuse conditions. final.json contains the last persistent B state.

## Run your own observations

```sh
export PYTHONPATH=full_engine
printf '[[0,1,1,2,3,5,8,13,21,34,55,89],[1,2,4,8,16,32,64,128,256,512,1024,2048]]' > observations.json
python cp85_run.py --input observations.json --out trial.json
python cp85_run.py --resume trial.json --revise --out revised.json
```

Input is an array of equal-length arrays of at least eight integers. Use 12 values for compatibility with the evidence. Combine --resume and --input to add new research problems. Use --steps for a maximum number of outer actions. The default --limit of 30,000 applies per ordinary attempt and to each round of the final generator extension. Repair and revision have their own budgets. Use trusted checkpoints. The runner stops when no eligible work remains.

To read models in acquisition order and forecast from a checkpoint, run

```python
import json
from psolve.b_rebuild import Research, run
with open('trial.json') as f:
    state = Research.load(json.load(f))
for model in state.bank:
    print(run(model, state.bank, 16))
```

The initial VM and online search live in full_engine/psolve/b_rebuild.py. The schedule optimizer and arithmetic-context extension live in b_revision.py and b_lift.py alongside it. The original CP84 entry documents and manifest are preserved under the CP84_ prefix in the integrated archive.
