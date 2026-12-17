# CP62 parameterized incidence interfaces — exposed G1 experiment

Frozen source: 2d6336135f7a0755d2d66872eb5be2258be6c91f4d4b1fee57fb63075e96cd29.
After freeze a legacy-mode regression exposed the local name 'interfaces'
shadowing the existing function. Repair renames the local only, in three
locations. Repaired source:
f2771aec51ff2a1c3b00e925b4c113d2936fc357f1b7a0109b25ac46ee59ae0b.
Frozen artifacts preserved unchanged; repaired-source replay separate.
CP62_PRECOMMIT.json commits source inventory, generator and protocol before
random draw (CP62_DRAW.json); generator is developer-authored; no independent
custody, no G2, no independent unseen-family claim.

| Metric | CP61 fixed | CP62 parameterized |
|---|---:|---:|
| certificates replayed | 10/16 | 10/16 |
| paid work including acquisition/search/overhead | 9,890,821 | 9,463,110 |
| ticks | 30,985 | 29,033 |
| total log events | 92,009 | 88,865 |
| consumed moved parameterized interfaces | 0 | 2 |

427,711 units reduction (4.3243%). Same outcomes on every branch. Both
arms fully execute and independently replay original proofs and entire
event ledger/checkpoint. All start empty. Paired inherited transfer:
branch 5 595,329 -> 219,230 (-63.17%); branch 7 423,135 -> 294,371
(-30.43%). Source interface pi:f58921e1e0f35ed57d3077ab24b4b8e68273e9cf1f08b47091a3cef268898442
learned from two consumed owners with slots at (1),(3,1). On targets
actual proof-consumed bindings moved respectively to (1),(3,1,1), and
(1),(3,2,1). The exact measured receipts, two owners, target programs
and proof certificates retained in PROOF_ARCHIVE.json. No source exact
path appears in the content-addressed pattern; generic relation constraints
computed by intersection. 25 observed interface offers (five per phase-1
frontier); 40 parameterized measurements, 20 of them composed; two direct
parameterized binding uses, zero parameterized composite winners.
No proof for either bounded-negative branch. Four other branches (two
paired nested-offset claims) remain bounded, not proved false. Increased
cost in several failed routes; not universal savings.

Exposed controls check ownership, moved consumption, three-origin
reacquisition after training, actual certificate replay, content name
and body tampering, target relationship violation, exact receipt prefix,
legacy mode restoration, composed offers, bounded negative. The numerical
operators and proof rule kernel unchanged. The grammar, facts, caps,
stage order, ranking and family generator are all supplied. This is
local source/patch delivery, not a GitHub push.

Repaired-source execution replay: 92,009 control events and 88,865
parameterized events exactly matched frozen event streams, log hashes,
terminal state, ticks and paid counters using the original startup identity
(for comparison); separate actual repaired-source hash recorded in each
replay result. The one-file compatibility repair did not change measured
execution.

Final full repaired-source regression: 70/70 passed (106.873 s).
Initial frozen-source regression: 69/70, the one legacy name-shadowing
failure described above; subsequent repaired regression and exact trace
replays verified the correction.
