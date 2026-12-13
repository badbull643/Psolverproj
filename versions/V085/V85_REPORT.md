# V85 · Daniel's audit and a second exact check

**13 December 2026 · follows V84 (exact corner-free values)**

## Daniel's audit (recorded as given)

> "Possibly yes. Both sequences appear to be previously untabulated, although I cannot conclusively establish publication priority. I searched OEIS, arXiv, mathematical literature, MathOverflow and public computational work. d>0 — No OEIS match even for the first seven terms. d≠0 — No OEIS match for the first nine terms. Both definitions are established in the literature, including papers by Younjin Kim and Ben Green, but I found no corresponding table of exact finite values."

## Second exact method: CP-SAT

- **Method:** OR-Tools CP-SAT. It shares no code or solver with the HiGHS integer program or the C branch-and-bound.
- **Without help it is too slow:** n = 8 did not finish in 4 minutes.
- **What made it fast:** valid sub-square cuts. Every k × k sub-square of a corner-free set is corner-free, so it holds at most f(k), the value already proved for k. The proof is inductive: f(k) for k < n must already be established.
- **Each run was capped at 5 minutes:**

| case | CP-SAT result | status of the value |
|---|---|---|
| n = 8, d > 0 | 37, optimal (1.5 s) | now three methods |
| n = 8, d ≠ 0 | 32, optimal (35–40 s) | now three methods |
| **n = 9, d > 0** | **45, optimal (46 s)** | **now two methods** |
| n = 10, d > 0 | found 53; bound 64, not closed | HiGHS only |
| n = 9, d ≠ 0 | found 39; bound 48, not closed | HiGHS only |
| n = 11 (d > 0), n = 10 (d ≠ 0) | stopped (no chance in the time cap) | HiGHS only |

## Where the sequences stand

- **Confirmed by at least two independent exact methods:**
  - d > 0, n = 1–9: 1, 3, 7, 11, 17, 22, 29, 37, 45;
  - d ≠ 0, n = 1–8: 1, 3, 6, 10, 14, 20, 25, 32.
- **One solver only (HiGHS, gap 0, no certificate):**
  - d > 0, n = 10–11: 53, 63;
  - d ≠ 0, n = 9–10: 39, 48.
- **Lower bounds with saved sets:** d > 0, n = 12: ≥ 73; d ≠ 0, n = 11: ≥ 52.

## Suggested OEIS route

- **Submit the doubly confirmed terms.** Name the definitions explicitly ("no (x,y),(x+d,y),(x,y+d) with d > 0", or "with d ≠ 0"). Add the single-solver terms only once a second method agrees, or label them in a comment as computed by one solver.
- **What would settle the remaining terms:** a SAT solver with proof logging (e.g. CaDiCaL with DRAT/LRAT output), or a longer CP-SAT run with symmetry breaking. A checked LRAT proof would be the strongest certificate.
- **Publication priority stays open,** as Daniel notes.

## Replay

`python replay.py` uses the standard library only. It checks every CP-SAT set and the claimed statuses.
