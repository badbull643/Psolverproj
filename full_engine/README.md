# PSolver v212 — full engine at CP70

This directory is an isolated, runnable snapshot of the complete CP70 Python package, plus the actual learned state. No checkpoint archives or historical reports are needed to run it. Python 3 and its standard library are sufficient for the CP70 demonstration. The engine is experimental, not a production integration.

From this directory:
```sh
python run.py
python run.py --seed-only
python run.py --term 'exists(x,integers(0,100),exists(y,integers(0,100),(x+y==58) and (2*x+3*y==156)))' --budget 120000 --output result.json
python run.py --save-book next_book.json
```
A certified result includes an independently replayed original-task certificate. Bounded is not a proof of unsatisfiability. --seed-only is a CP69 prior baseline, not an entirely blank engine.

## Read in this order
- `psolve/hypersection_discovery.py`: CP70 hypergraph incidence extraction, executable sections, joint projectors, metered search and proof reconstruction.
- `psolve/adaptive_collection.py`: earlier methods; CP70 imports its actual dependencies at the top of hypersection_discovery.py.
- `psolve/universal_discovery.py`, `psolve/program_kernel.py`, `psolve/base_objects.py`, `psolve/scoped_proof.py`: discovery, execution, objects and proof.
- `learned_book.json`: the CP70 training book including named sections, joint projectors, inherited prior and utility stats. This is not an oracle or evaluation-derived book.
- `seed_prior.json`: the exact merged CP69 prior used before CP70 training.

The canonical development source remains ../v212_self_application/strict_source/psolve. This package is a frozen mirror, not a second independently maintained engine. See ../START_HERE_CP70.md for the project goal, evidence, limitations and next steps.
