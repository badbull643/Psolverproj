# V184 open growth — research result (2026-12-15)
Experimental branch; inherited V183/default remains untouched.

## Result
432 cold runs: 9 arms × 48 literal finite cut tasks. Regression = exact
V183 24 (exposed); fresh = 24 assistant-authored after source freeze.
Each has 20 feasible tasks and 4 global obstructions; all 72 obstruction
runs certified; every primary record independently replayed. No process
failures. 30,000 paid cap and 6s requested wall budget per task in all arms
(12s watchdog; old controls keep cost5). Paid units count different events
across kernels; compare CPU/rows as well, not an identical work metric.

| Mode | Regression cuts/20 | Fresh cuts/20 | Total/40 | Total paid (48 runs) | Named cut uses |
|---|---:|---:|---:|---:|---:|
| v180-raw | 12 | 9 | 21 | 609906 | 0 |
| v180-witness | 11 | 7 | 18 | 735286 | 0 |
| v181-direct | 12 | 9 | 21 | 600603 | 0 |
| v181-adaptive | 14 | 9 | 23 | 615958 | 0 |
| v183-debt | 14 | 9 | 23 | 588661 | 0 |
| v184-open | 12 | 10 | 22 | 717953 | 0 |
| v184-obligation | 20 | 18 | 38 | 91755 | 0 |
| v184-open-transfer | 10 | 5 | 15 | 827068 | 10 |
| v184-obligation-transfer | 16 | 14 | 30 | 382614 | 5 |

Best arm: 95% vs V183 57.5% (15 paired gains, zero losses; six exposed
regression recoveries and nine fresh gains). Common 23 successes: 8027
paid vs 78630 (roughly 9.8x fewer counted units, not identical operations).
Total CPU 13.75s vs 19.01s for 48 child processes, including startup.
95% is on finite feasible tasks in these cohorts only. No more time or
budget was given. Expression primitive cost >5 in 16 of 38 best-arm cuts;
max 22. Thus ceilings genuinely removed, but the principal observed gain
is literal subexpression access combined with unrestricted composition,
not structural freedom in isolation (22/40 vs 23/40).

Two fresh unresolved are 04 (remainder independent guard) and 12 (absolute
difference vs independent value), both reach paid cap; unsupported op
semantics in supplied primitive language may contribute, not a proof
that no composition could solve them. Fresh 15 quotient did solve.
No manual witnesses/target separators fed to any arm.

## Persistent knowledge experiment
20 earlier V182 positive literal problems, 18 cuts, 45 typed definitions
(35 bool, 10 int; 3 dependent on earlier definitions; arities 1..4).
Total training 97184 paid = 93020 solve + 4164 promotion; recorded separately.
Every promotion's origin replayed, append-only snapshots included. Training
uses no old solved records or current evaluation cases. Frozen catalogue
in both transfer arms; no evaluation promotion. Named cuts: 10/15 in
open-transfer, 5/30 in obligation-transfer. Open-transfer gains 3, loses 10
relative to open; obligation-transfer gains 0, loses 8 relative to obligation.
45 productions compete with 16 base operations; round robin plus eager
catalogue validation increases expense and can prevent deeper composition.
This is evidence of a search allocation problem, not of beneficial
end-to-end transfer yet. No transfer made default.

## Robustness
Independent scalar replay checks the original finite domain for all
certified cuts, obstructions, and progress losses. Post-hoc replacement
grid {-5,-2,0,1,5} for int, cross product for pair, both bools: V184
obligation 31/38 cuts had zero implication violations (15/20 regression,
16/18 fresh); V183 19/23 (12/14 and 7/9). Thus seven of the best arm's
original-domain cuts do not satisfy implications on the extended grid.
This diagnostic does not test strictness on replacement grid and is not
a general theorem proof. No universal correctness or blind generalization
claim. Study not independently blind, fresh author is also engine author.
One fresh draft (03) was corrected to have two strict middle points after
label-only check, before final input freeze and any evaluation; draft
manifest/check retained. No engine tuning after frozen source.
Full inherited broad regression not run; default unchanged.

## Provenance
Source freeze 630f73c2eaa380daa5881c9082816d2ec1e35545
Input freeze 7bd10e1322f2db386af0c6d382f9ef76a08094c7
Catalogue freeze 8465a20989a62fcb8269dec482e50a60ab3332ad
61 unit tests passed before freeze and rerun after primary (see logs).
See V184_PROTOCOL.md, HARDCODED.md, aggregates.json, outcomes.csv,
posthoc_extended_grid.json and RESEARCH_HANDOFF.md. Raw complete archive
has original records, training snapshots and replay files.
