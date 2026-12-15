# Psolver V190 — autonomous proof-obligation agenda (G1)

Experimental successor to V189. A partial proof is a resumable
continuation with typed holes; independent alternative constructions
compete in one metered agenda. Closed subproofs are replay-checked
before sharing. The final proof program remains a portable certificate.

- [Measured results](STATUS.md)
- [Rules, checker and caveats](THEORY.md)
- [Frozen protocol](PROTOCOL.md)
- [Per-run outcomes](outcomes.csv)
- [Example certificates and agenda traces](examples/)
- [Next research step](RESEARCH_HANDOFF.md)

The branch is a source delta atop V189 / V188 / V187. Reproduce from
a fresh checkout of this branch:

```sh
(cd v189_development && python bootstrap.py && PYTHONPATH=. python audit/make_inputs.py)
cd v190_development
python bootstrap.py
PYTHONPATH=. python audit/make_fresh.py
sha256sum -c source_frozen.sha256
sha256sum -c harness_frozen.sha256
sha256sum -c inputs_frozen.sha256
sha256sum -c reference_frozen.sha256
PYTHONPATH=. python -m unittest discover -s tests
PYTHONPATH=. python audit/run.py
PYTHONPATH=. python audit/reference_fresh.py
PYTHONPATH=. python audit/score.py
```

Dependencies: Python 3, SymPy, greenlet, plus inherited dependencies.
The runner requires fresh result directories. To run one task:

```sh
PYTHONPATH=. python -m psolve.agenda_engine cases/v190_fresh/01.json \
  --cap 300000 --seconds 6 --catalogue control/v187_templates.json --out answer.json
```

The `--no-reuse` switch disables exact search-obligation sharing, but
keeps policy-free checker memoization. `--quantum` controls cooperative
suspension interval in paid operations. A mathematical result is accepted
only after certificate checking; unresolved is not a negative proof.
The engine is single-process/single-thread cooperative; concurrent tasks
should run in isolated processes. Do not interpret the regression score
as mathematical completeness or autonomous discovery of new inference laws.
