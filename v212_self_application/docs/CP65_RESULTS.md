# CP65 — G1 competed structural views, exact frozen benchmark

CP65 source c2e82c1b7fbccf9d562dd9a9d7b2b28378f39835251f8c8b2e7b1a4c07072754
frozen before external panel selection. CP63 exact frozen baseline
b4750ee2ee1cc654df15a084c6bdf4fe46a5733d8c3896c460ab30824647c088.
CP65 two arms have identical source and differ only in learned_views flag.
All empty start, 3M paid/4000 transitions, 1GiB worker config. Retain three
CP63 training roots, two randomized single-occurrence training roots,
one fresh in-family validation, four selected external tasks (three
positive and one no-integer control); validation/external paired
cold/inherited. Dataset is externally authored but not independently
custodied; selection, formalization and execution developer controlled.
Original tasks solved as bounded existence, not full solution sets.
Sources manifest documents two section fallbacks, including a Chapter
7 review subsection corresponding to quadratic equations after no
eligible fresh literal product in primary section/earlier fallbacks.
No post-freeze change to candidate. No G2.

| Metric | CP63 | CP65 grammar-only | CP65 acquired views |
|---|---:|---:|---:|
| Certificates replayed | 10/15 | 10/15 | 10/15 |
| External positives cold | 2/3 | 2/3 | 2/3 |
| External positives inherited | 2/3 | 2/3 | 2/3 |
| Full paid work | 9,827,467 | 9,006,209 | 9,152,651 |
| Ticks | 28,335 | 22,439 | 22,333 |
| Events exactly replayed | 91,716 | 80,043 | 79,504 |
| External cold total branch paid | 3,264,159 | 2,665,112 | 2,665,112 |
| External inherited total branch paid | 3,538,248 | 3,147,106 | 3,199,149 |
| Learned external view consumed | 0 | 0 | 2 |
| Learned external relocated view consumed | 0 | 0 | 1 |

Grammar-only 8.3568% full paid reduction vs CP63; learned 6.8666% vs CP63,
1.6260% higher than grammar-only (learning cost not justified by solve count).
Same solve outcomes in all arms. Training five and inherited validation
certified, cold validation bounded. External linear and nonlinear all
certified; rational and bounded negative all unresolved. Independent exact
Fraction oracle validates all reported new training, validation and external
witnesses (original inherited three training roots checked by proof replay).
No false certificate. Rational singularity x=0 excluded by oracle.

| External problem, total branch paid | CP63 cold | views cold | CP63 inherited | grammar-only inherited | learned inherited |
|---|---:|---:|---:|---:|---:|
| 4x-3=5 | 104,090 | 65,345 | 257,508 | 207,291 | 208,622 |
| 5/6+3/x=1/3 | 1,181,674 | 1,238,710 | 1,180,602 | 1,302,853 | 1,339,126 |
| (x-3)(x+10)=0 | 739,781 | 58,106 | 874,806 | 199,673 | 212,823 |
| 1/2-(1/3)x=4/3 | 1,238,614 | 1,302,951 | 1,225,332 | 1,437,289 | 1,438,578 |

Nonlinear cold 92.1455% paid reduction; acquired arm inherited 75.6720%
less than CP63 inherited, grammar-only even cheaper. Plain view projects
literal 3, which certifies the product; learned view yields -10. Neither
is evidence of general algebraic factoring. All baseline proofs and new
arm proofs were ordinary checked existence introductions.

Proof provenance: acquired sv:7ed50dcafbe54d6a8a93e3c4872cfde08e1a1472e20f6d060020a3778f6e3136
is a content-addressed ordered projection program (sv/pick over a
generic relational view). One checked source sufficient, not a recurrent
multi-origin contract; no source numeric values, absolute paths or
witness arithmetic operators in its definition. Origin branch 3
addition (source subtraction construction, [3,2] and [3,1,2]).
Consumed branch 4 via different arithmetic head (division) and moved
projection [3,1,1]; branch 8 external linear same coordinates and
subtraction; branch 12 external nonlinear changed projection [3,1,2,2]
and subtraction. The linear witness 2 can arise from 5-3, incidental
rather than a demonstrated algebraic invariant; nonlinear witness -10
from 0-10. These prove the bounded claims only. No new external
certificate over grammar-only/cold. CP65 demonstrates actual acquired
view replay/rebinding, not decisive autonomous discovery. All 15 branches
admitted the generic view frontier; eight single-focus branches each
including rational. Rational acquired six launched, six refused, no
winner; new grammar improves admission but not solving. Negative
remained bounded, not a proof of nonexistence. CP65 learned totals three
acquired wins, 26 launched, 23 completed refusals, six aliases; unlaunched
offers not refuted. Two relocated wins including one external.

76/76 regression tests passed, including actual source consumption,
changed arithmetic constructor, moved path, exact checkpoint validation,
single-focus admission, no acquisition with flag off, tampered definition
and path refusal, negative bounded. Both CP65 execution traces replayed
all events exactly under original trace comparison. CP63 first replay
failed because Python tuple vs decoded JSON list in telemetry, despite
identical serialized form. Diagnostic confirmed sole first mismatch
name_observations tuple/list; corrected EXTERNAL comparator to compare
canonical JSON serialization (same worker canonical hash), no candidate
edit, then reproduced all 91,716 events, terminal checkpoint and exact
paid ledger. First failure and diagnostic retained. Total 251,263 events,
30 root certificates, independent curriculum replay empty startup verified.
CP54-to-CP65 and CP63-to-CP65 patches applied to clean baseline copies and
source inventory verified; no remote push. See CP66_PROPOSED.md.
