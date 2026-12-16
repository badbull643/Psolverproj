# Psolver V191 — checked inference-program discovery (G1)

Experimental successor to V190. Inference schemas now form a typed
data-level program space. The agenda can search legal compositions of
their semantic contracts and instantiate parameter holes from a problem's
denotation. Checked proof programs can be generalized into a reusable
method library, without retaining their concrete problem bindings.

- [Measured results](STATUS.md)
- [Rules, checker and limits](THEORY.md)
- [Frozen experimental protocol](PROTOCOL.md)
- [Typed schema registry](schema_registry.json)
- [Learned method library](library.json)
- [Training provenance](training_summary.json)
- [Per-run outcomes](outcomes.csv)
- [Example certificates](examples/)
- [Next research step](RESEARCH_HANDOFF.md)

This branch is a source delta atop V190 / V189 / V188 / V187. From a
fresh checkout, regenerate the inherited sources and inputs before
running the frozen evaluation:

```sh
(cd v189_development && python bootstrap.py && PYTHONPATH=. python audit/make_inputs.py)
(cd v190_development && python bootstrap.py && PYTHONPATH=. python audit/make_fresh.py)
cd v191_development
python bootstrap.py
PYTHONPATH=. python audit/make_training.py
PYTHONPATH=. python audit/make_fresh.py
for f in source harness training library inputs reference; do
  sha256sum -c "${f}_frozen.sha256" || exit 1
done
PYTHONPATH=. python -m unittest discover -s tests
PYTHONPATH=. python audit/run.py
PYTHONPATH=. python audit/reference_fresh.py
PYTHONPATH=. python audit/score.py
```

Dependencies: Python 3, SymPy, greenlet, C++17 compiler for independent
permutation references, plus inherited dependencies. Use fresh results
directories. The checked and frozen `library.json` is supplied; the
optional training experiment is `PYTHONPATH=. python audit/train.py`.
Run that in a separate copy so it cannot alter the primary library.

To run one task with the learned library:

```sh
PYTHONPATH=. python -m psolve.discovery_engine cases/v191_fresh/01.json \
  --cap 300000 --seconds 6 --catalogue control/v187_templates.json \
  --library library.json --out answer.json
```

Omit `--library` to use the empty method library. A method proposal is
not trusted: concrete bindings and semantic contracts are replayed.
An unresolved result does not constitute a proof of impossibility.
V191 still composes authored primitive laws; it is neither a complete
general mathematical solver nor an autonomous theorem-invention system.
