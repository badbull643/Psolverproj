# CP63 — G1 proof-composition development result

Frozen source: b4750ee2ee1cc654df15a084c6bdf4fe46a5733d8c3896c460ab30824647c088.
Source inventory, generator text, generator dependency, configuration and
protocol hashed before randomized instance draw. Both arms use the same
strict source and literal missions, differing only by the PC flag. Original
two training roots, a generated third train and validation, five paired
transfer roots. All start empty. This is a deliberately authored development
family; no independent custody and no G2. Exact proof kernel unchanged.

| Metric | CP62 control | CP63 proof composition |
|---|---:|---:|
| certificates replayed | 7/15 | 9/15 |
| inherited positive validation/transfer roots | 3/5 | 5/5 |
| paid work (all work) | 13,226,490 | 11,284,499 |
| execution ticks | 38,452 | 29,538 |
| log events | 122,405 | 92,456 |

1,941,991 fewer paid units (14.6826%). Both independent curriculum replay
checks reported empty startup and original root certificates. Third training
root and positive validation both certified, with branch costs reduced
762,880 -> 429,395 and 702,329 -> 385,027 respectively. Compound closed
region transfer branch 6: bounded 1,460,726 -> certified 634,885; branch 8:
bounded 1,352,969 -> certified 518,474. Branch 10 already certified by CP62
and CP63 cost increased 161,794 -> 478,101 (195.50% increase); negative
candidate branch 14 remained bounded and cost increased 4.86%. No proof
of negative claim or nonexistence inferred from unresolved search. Both
cold arms certified only the plain relocated target. No performance gain
asserted for arbitrary tasks.

The same composed name
pc:32f546c74f015db602b7e6d36dcf879447b5a2ee721bd182a9a46163e1c1a7b3
was proof-consumed on train branch 2, then branches 4, 6, 8, 10. The
measured reach slot moved from [3,1,1,2] to [3,2,2,1], [3,1,1,1],
[3,2,1,1], [3,1,2,2] respectively; closed numeric region slots also
rebound. Branch 12 consumed the two-input name
pc:36f56c69bfca6bebd9863f13562401cb9b4e048407def26642db95104fb0a754.
The names contain neither numeric constants from sources nor coordinates;
they contain the typed constructor skeleton and PI definition. The
source proof-construction recipe is learned from a single checked origin,
the measurement capability requires two distinct origins. The retained
promoted capability is not a new proof axiom. Source proof quote is
actual canonical replay work, not a causal estimate of target savings.

73/73 regression tests passed, including the three new controls verifying
checked consumption, promotion, different bindings, whole closed region
use, exact checkpoint/receipt replay, tamper refusals, absence of offer
without inherited origins, and negative bounded behavior (125.569s).
The grammar, slot types, ranking, fallback and bounds remain supplied.
Local patches only; no remote GitHub push.

The focused candidate provenance audit reproduced all contract proposals
and PI measurement receipts and checked exact source root demands and
returned proofs. 50 distinct per-frontier proof-composition offers,
18 launched, 12 completed refusals, six completed checked winners;
32 unlaunched proposals are censored rather than failed proofs.
Four consumed winners used a previously proof-consumed composed name
with different slot vectors. Candidate full execution trace reproduced
92,456 events, ledger and terminal checkpoint. Control trace is checked
separately in its archive.

Control full execution trace also exactly reproduced 122,405 events,
terminal checkpoint, and paid ledger. No post-freeze strict source edits.
