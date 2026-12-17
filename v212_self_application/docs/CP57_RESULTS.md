# CP57 results — exposed development panel

Frozen source: f3c877a9561c363e1f3b786b3a9e6eaee890c5883e38e3bf9da234a01198dab6.
No independent unseen custody; primary_discovery=false.

| Arm | Matched certified / 14 | Matched branch paid | Full paid | Replayed certificates |
|---|---:|---:|---:|---:|
| CP56 | 2 | 13,762,088 | 13,978,708 | 2 |
| CP57 programs | 9 | 7,383,236 | 7,458,866 | 9 |
| CP57 programs + interfaces | 9 | 7,655,563 | 7,731,530 | 9 |

CP56 also ran one auxiliary training/practice branch (139,815 branch paid); it is included in the complete ledger, excluded from the original-claim match. Matched program-only cost fell 46.35%; full cost fell 46.64%. Interface mode added 3.69% matched cost (3.66% full), no extra certificates.

| Original claim | Mode | CP56 outcome / paid | Programs outcome / paid | Interfaces outcome / paid |
|---:|---|---|---|---|
| 0 | train | bounded / 1,142,202 | certified / 212,231 | certified / 212,231 |
| 1 | train | bounded / 1,076,163 | certified / 254,098 | certified / 268,628 |
| 2 | cold | bounded / 1,139,978 | certified / 198,227 | certified / 198,227 |
| 2 | candidate | bounded / 1,097,931 | certified / 138,827 | certified / 152,852 |
| 3 | cold | bounded / 1,139,810 | certified / 188,646 | certified / 188,646 |
| 3 | candidate | bounded / 1,108,177 | certified / 133,702 | certified / 146,951 |
| 4 | cold | bounded / 1,148,918 | bounded / 1,133,495 | bounded / 1,133,495 |
| 4 | candidate | bounded / 1,078,604 | certified / 165,133 | certified / 179,229 |
| 5 | cold | bounded / 1,111,371 | bounded / 1,074,171 | bounded / 1,074,171 |
| 5 | candidate | bounded / 1,080,033 | bounded / 1,094,118 | bounded / 1,116,531 |
| 6 | cold | bounded / 1,305,602 | bounded / 1,304,761 | bounded / 1,304,761 |
| 6 | candidate | bounded / 1,208,684 | bounded / 1,095,636 | bounded / 1,269,870 |
| 7 | cold | certified / 62,347 | certified / 158,911 | certified / 158,911 |
| 7 | candidate | certified / 62,268 | certified / 231,280 | certified / 251,060 |

Winning first-training AST (human-readable):
    gp/scalar(sub,
      gp/fold(add, gp/set(intersection, gp/incident(identity,(1,)), gp/reach((3,1)))),
      gp/fold(add, gp/set(intersection, gp/incident(identity,(1,)), gp/reach((3,2)))))

The source AST was not included in the input; its primitive language and bounded two-region skeleton were supplied. All selected numeric reductions use standard checked local rules. The second training task independently reused the AST in a new whole witness construction; both new region sizes and offset arithmetic transferred. Negative bounded and nonlinear tasks remained bounded. CP56 one-sided case remained cheaper.

Program-only: 336 valid measurement-program offers across 14 branches, 86 compound offers, 9 consumed programs (7 compound), 4 owned-program reuses (1 independently of whole recipe), 13,781 audited occurrence steps. Interface arm: same program counts, 20 compiled interfaces, 569 actual interface admissions comprising 1,218 checked placements, 13,233 audited occurrence steps. No assumption of numerical equality or reuse of a target proof.

51 prior regression controls and 3 new controls passed. The audit initially used a plain Arena for catalogue validation; observed prices differed from the frozen RuntimeArena representation. It was corrected to use the declared runtime (no candidate source or benchmark changes). Prices are representation-specific.
All three postrun audits completed; 20 independently replayed ordinary certificates and 43,556 occurrence steps (16,542, 13,781, 13,233) reconstructed with exact observations/costs.
