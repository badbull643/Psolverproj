# V77 · Replay and reproduction

Start with the [report](V77_REPORT.md), the [claim ledger](CLAIM_LEDGER.tsv) and the [moves and witnesses proposal](MOVES_AND_WITNESSES.md). The six notes in `notes/` give the detail, in this order:

1. TENSOR_IDEAS
2. ESCALATION
3. GENERALITY (rounds 1 and 2)
4. GOLOMB
5. INVARIANCE_GAP

V77_DESIGN_NOTE holds the design for the frozen implication experiment, which has not been run.

## Replay (standard library only)

~~~sh
python replay.py
~~~

The replay re-checks, without NumPy or any solver:

- every reported set against its problem's definition, and its size against the ledger;
- every exported language certificate, with integers only;
- the two coset-language witnesses;
- the exact r₃ references (by brute force up to n = 26);
- the six invariance-gap decisions.

It takes a few seconds. It does not rerun the searches.

## Full reproduction (optional)

The searches need Python with NumPy, SciPy and CVXPY (with SCS), plus a C compiler. Run from `code/` with `../outputs` as the output folder. The times are approximate, on one cloud core. Searches stop at time caps, so the rows that depend on a cap can vary with machine speed.

| Command | Produces | Time |
|---|---|---|
| `python v77_design_checks.py <V76 Tensor_Geometry folder> ../outputs` | A_, B_, C_ (Helly certificates, controls, rounding rung) | < 1 min |
| `python coset_discovery.py ../outputs` | D_ (coset language) | about 1 min |
| `python orbit_escalation.py ../outputs 300` | E_ (orbit escalation) | about 10 min |
| `python group_search.py ../outputs 600` | G_ (round-2 groups) | about 20 min |
| `gcc -O3 -march=native -o mis_ils mis_ils.c` then `./mis_ils 7 5 300 3 ../outputs/G_incumbent_q7_d5.txt out.txt` | F_ (local search) | 5 min per run |
| `python general_escalation.py ../outputs 60` | H_ (θ′ engine, two families) | about 22 min |
| `python hyper_escalation.py ../outputs 120` | K_ (k-wise engine, caps) | about 12 min |
| `python exact_certificates.py ../outputs 150` | L_ (exact certificates) | about 11 min |
| `python check_certificate.py ../outputs/L_certificate_oddcycle_q7_d4.json` | Check one certificate | seconds |
| `gcc -O3 -o golomb_dfs golomb_dfs.c` then `./golomb_dfs 14 127 240` | Golomb baseline | up to 4 min per run |
| `python golomb_escalation.py ../outputs 240` | M_ (Golomb quotient escalation) | about 36 min |
| `gcc -O3 -o r3_exact r3_exact.c` then `./r3_exact 60 > ../outputs/N_r3_exact.txt` | Exact r₃ references | < 1 s |
| `python invariance_gap.py ../outputs 60` | N_ (invariance gap, quotient execution) | about 7 min |

Output prefixes: A–C design checks; D cosets; E orbit escalation; F local search; G round-2 groups; H θ′ engine; K k-wise engine; L certificates; M Golomb; N invariance gap. Sets are stored one point per line as digit strings, and rulers as JSON lists in the CSVs.

## What was charged and what was not

- Method times include search and per-language bounds. They exclude verification and file writing.
- Where a method was given information, the note says so: a seed set, the optimal length for the Golomb baseline, or known optima used only for scoring.
- No human experiments were run. Qwen remained paused.
