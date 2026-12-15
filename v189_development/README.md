# Psolver V189 — Unified composition (G1)

V189 is an experimental recursive proof-program engine. The source
denotation can be projected, factored into independent subgoals,
grounded into forbidden sets, transformed into local polynomial fibres,
contracted via sparse relations or summarized by residual statistics.
Nested quantifiers recursively request their own proofs; real
optimization can restrict to an affine chart and prove a quadratic
support identity. The checker validates the selected instructions
rather than repeating the proposal policy.

- [Measured results](STATUS.md)
- [Typed instructions and limitations](THEORY.md)
- [Frozen protocol](PROTOCOL.md)
- [Individual outcomes](outcomes.csv)
- [Learned materialization fragments](library.json)
- [Example certificates](examples/)
- [Research handoff](RESEARCH_HANDOFF.md)

This branch contains a V189 delta over V188 and V187. In a fresh checkout:

```sh
cd v189_development
python bootstrap.py
PYTHONPATH=. python audit/make_inputs.py
sha256sum -c source_frozen.sha256
sha256sum -c inputs_frozen.sha256
sha256sum -c harness_frozen.sha256
sha256sum -c learning_frozen.sha256
sha256sum -c scoring_frozen.sha256
PYTHONPATH=. python -m unittest discover -s tests
PYTHONPATH=. python audit/run.py
PYTHONPATH=. python audit/reference_fresh.py
PYTHONPATH=. python audit/score.py
```

Requires Python 3, SymPy and inherited dependencies. Use a fresh output
directory (runner refuses to overwrite previous jobs). The checked-in
library is frozen; re-run training separately in a clean checkout with
`PYTHONPATH=. python audit/train.py`. This is experimental G1 research,
not a Qwen project or a claim of general completeness.
