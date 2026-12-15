# Psolver V186: Autonomous solving programs (experimental G1)
See [STATUS.md](STATUS.md) for results, [THEORY.md](THEORY.md) for
semantics and remaining hardcoding, [PROTOCOL.md](PROTOCOL.md) for
the frozen comparison, [RESEARCH_HANDOFF.md](RESEARCH_HANDOFF.md)
for next architecture. No promotion to default.

Example from v186_development:
```sh
gzip -dk catalogue.json.gz  # not needed if already extracted from full archive
PYTHONPATH=. python -m psolve.program_engine cases/fresh_transfer/01.json --cap 300000 --seconds 6 --catalogue catalogue.json --out answer.json
```
The empty-catalogue arm omits --catalogue. Input uses validated V185
portable term schema. It is not arbitrary Python code. New program
derivation and standalone verification: psolve/program_engine.py,
psolve/program_kernel.py, psolve/literal_eval.py. The full raw experiment archive was locally extracted and verified (2,507 manifest entries), but publication of its remaining opaque archive parts was blocked. This browsable branch publishes reviewed textual reports, inputs, code, aggregate and per-task results, and reproduction scripts. The raw archive is not published here.
