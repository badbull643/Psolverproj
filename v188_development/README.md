# Psolver V188 — Proof-program synthesis (G1)

V188 constructs and verifies alternate mathematical representations:
preferred-value cover proofs, integer polynomial fibres, finite residual
statistics and algebraic quadratic identities. V187 remains an explicit
metered fallback; design synthesis is separate. No Qwen work.

- [Results](STATUS.md)
- [Theory and checker contracts](THEORY.md)
- [Protocol](PROTOCOL.md)
- [Per-problem outcomes](outcomes.csv)
- [Learned proof fragments](library.json)
- [Next research step](RESEARCH_HANDOFF.md)

This directory is a delta layered on the V187 directory in the same
branch. In a fresh checkout, run:

```sh
cd v188_development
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

Requires Python 3 and SymPy (the inherited engine also has its original
dependencies). Run in a fresh output directory; runner refuses to
overwrite existing job directories. The published `library.json`
is frozen for reproducibility. Reproduce training separately in a clean
checkout via `PYTHONPATH=. python audit/train.py`; it writes a new
library from the 48 exposed cases and may differ if wall limits bind.
The source freeze precedes fresh task authoring; local input/harness and
learning checksums were frozen before their corresponding phases.
