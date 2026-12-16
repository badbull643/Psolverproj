# V207 development checkpoint 1 — compact denotation proof recovery
Parent: V206 branch psolver-v206-cross-domain-acquisition, commit 421f47d63f04c5988887951fbf85f302377dbdbe. V206 unchanged. This is exploratory development, not V207 source freeze or a prospective benchmark. No fresh test literals created and no G2 work.

## Archive census
All 380 historical cases cross-referenced with the V206 primary results and V204 checked proof envelopes. 369 historical verified results, of which 102 are retained and 267 missing. V191 discovery is the largest missing group: 151 of 173, with 22 retained. Among its missing program trees, fibre occurs 154 times (instruction occurrences, not cases), network 69, statistic 48, product 10. The census also reports other proof kinds. This motivates compact denotation contracts, not family-specific routing. The census inspects task-bound historical certificates, not a fresh replay of all 369.

## Actual source recovery
Source selection: all V191 discovery certificates in the v191_fresh archived cohort plus all historical V191 program trees whose operation counts equal one lower, one product and four fibre. 10 sources accepted (7 initial and 3 additional). Original parent root verifier and instrumented original V191 replay both completed and agreed with the archived scalar. 62 replay events (10 closed, 24 finite, 28 typed-instruction), 73 portable state records across source traces, 10 unsupported opaque snapshot occurrences (8 RealProgram, 2 Projected). Trace state content hashes and parent/child paid intervals checked. Original replay work 229410, instrumented replay 222371, separate development expenses. Snapshot encoding itself is offline instrumentation and not charged as inference. Old kernels only in teacher environment; old original checker is not embedded in V207 prototype.

## First independent B contract
Standalone prototype/compact_product.py accepts a restricted typed subset of product aggregate tasks: independent univariate integer range coordinates, factorized conjunctions and additive polynomial scores, exact polynomial sign intervals and simple congruences, plus explicitly metered local enumeration when proposed. Deterministic structural checking verifies coordinate scope, child coverage and whole task identities. The original V189 polynomial-sign and CRT mathematical ideas are supplied priors, not discovered. Given a degree bound proven from syntax, Newton differences give exact progression sums. No archive answer lookup, legacy import or routing by problem id. The product root combines mass and total pairs by (m,n)*(p,q)=(mp,np+mq). The prototype is separate from the isolated V206 engine and has no acquired rule or search policy yet.

Three actual original product-of-mass/total fibre proof structures were independently translated into alternative checked B certificates and replayed in fresh arenas. Fourth recovered product source v196_fresh/14 uses count and a sequence carrier; excluded explicitly and not claimed solved.
| Source (exposed) | Verified result | Construction paid | Replay paid |
|---|---:|---:|---:|
| v189_composition/02 | 878787786515152613636361 | 435 | 1089 |
| v190_fresh/03 | 321835696462932988 | 438 | 1656 |
| v191_fresh/10 | 198197157600643030830 | 455 | 1411 |
These cases were unresolved by V206. Source witness modes supplied from old proof shape; no general solving claim or speedup comparison against full inference. All 11 development tests passed (20 generated tiny exact product comparisons and 100 randomized polynomial sign partitions, plus tamper, budget, scope and empty-domain tests). No prospective primary experiment performed.

## Limits / next steps
Current code restricts components to one coordinate per factor, simple conjunctions, unit integer ranges, simple congruences on a coordinate, integer polynomial scores, no inequality coupling, no sequence carriers, no extrema or algebraic reals. Reject rather than guess. Generalize the denotation carrier to an exact finite expression DAG and checked component partition (connected scopes, not univariate pattern routing), then local finite cover/quotient as alternate leaves. Lower original fibre and explicit typed inference steps into real B tasks, with portable representation of Projected and RealProgram deferred until exact contracts can be supplied. Train on actual concrete trace DAGs and require at least two distinct source missions for every induced rule, no answer constants. Learn candidate child obligation formation and combine through B inference rather than a hand-authored top-level product solver. Keep all 10 source records and failure reasons.
Only after code, acquired catalogue and protocol frozen, author fresh literal/reference tasks and run matched isolated V206/V207 experiments and old-library/leaf-only controls. Report all negative results, prior budget, acquisition and checking work. No G2 or promotion to main.

## Reproduction
Place this folder beside verified v205_development and v206_development archives. Use Python 3.12 and inherited dependencies.
```sh
PYTHONPATH=../v205_development python audit/archive_inventory.py
PYTHONPATH=../v205_development python audit/recover_traces.py
PYTHONPATH=../v206_development/lean_source:. python audit/prototype_replay.py
PYTHONPATH=../v206_development/lean_source:. python -m unittest discover -s tests -v
```
Use a disposable copy to rerun outputs; raw development evidence is hashed.
