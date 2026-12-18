# Running CP81

Use Python 3.12 and the standard library. On the psolver-cp81 GitHub branch, start inside CP81. In the full archive, start at the extracted package root. The branch includes the runtime modules used by these experiments. The full archive also includes earlier checkpoints, recorded evidence and the superseded pilot.

```sh
export PYTHONPATH=full_engine
python -m unittest test_cp81
python cp81_experiment.py
python cp81_direction.py
python cp81_feedback.py
python cp81_comparison.py
python cp81_symbolic.py
python verify_cp81.py
```

The five experiment scripts create local JSON records consumed by the verifier. Reproduction takes a few minutes. Keep an untouched copy if you need the original records. The full archive can run the verifier immediately. Use `python -m unittest discover -p 'test_*.py'` there for all 80 tests.

## Try one question

```python
from cp81_experiment import L, O, U, C, task

meter = U.Meter(260000)
arena = O.Arena(meter)
lab = L.Lab(arena, meter)
root = task(arena, '17*x+53==138')
answer = lab.solve(root)
if answer:
    C.replay(arena, meter, root, arena.unpack(answer['proof']))
    print(O.show(arena.unpack(answer['program'])))
```

A laboratory retains its programs and generators between requests. To allow another request 260,000 units, set `meter.cap = meter.paid + 260000` before constructing the next task. Call `lab.solve(root, learn=False)` for isolated evaluation. An unresolved request means this search did not certify an answer. It does not imply the statement is false.
