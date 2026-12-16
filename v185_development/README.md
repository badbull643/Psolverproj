# Psolver V185 experimental G1 entry
A unified data-only literal question (see V185_PROTOCOL.md) and controller.
Example:
```json
{"schema":"psolver-v185","kind":"evaluate","parameters":{"n":20,"zero":0,"one":1},"term":"count(q,sequences(integers(zero,one),n),forall(i,integers(zero,n-2),not(q[i]==one and q[i+1]==one)))"}
```
From this directory: python -m psolve.mission_engine problem.json --out
answer.json --seconds 6 --cap 300000 --policy policy.json --knowledge
knowledge.json . Supply one line or shell continuation. Optional --route
residual/inherited/construct-empty/construct-reuse for ablations.
Construction uses kind construct, inputs (typed domains), parameters and
either output/condition (result is the prospective output) or
antecedent/alternative/conclusion. Every accepted construction is checked
on every declared finite row. Model-free, no external answer service.
Existing engine paths retained. Linux is the tested environment; inherited
multiprocessing uses fork. No claims over all mathematical problems.
