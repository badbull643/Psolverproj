# V104 development suite

31 problems used only to build and debug the solver; never used for claims (charter §5). Statements are in Claude's own wording.
**The solver must never read `answer.json`.** Answers were checked independently by the scripts in `verification/`.

| ID | Domain | Answer type | Source | How the answer was checked |
|---|---|---|---|---|
| O01 | olympiad | integer | BMO1 2026/27 P1 (exposed: used in the BMO1 test) | brute force n<=11 and exact count at n=26 |
| O02 | olympiad | integer | EGMO 2026 P1 (exposed: used in V97) | brute force for 2x2 and 4x4 boards (1 and 4); official answer 1013^2 |
| O03 | olympiad | integer | classical (derangements) | brute force n<=7 against the closed form |
| O04 | olympiad | integer | classical | brute force n<=14 against the recurrence |
| O05 | olympiad | integer | classical | recurrence |
| O06 | olympiad | integer | AIME 2006 I | brute force |
| O07 | olympiad | integer | AIME 1999 | search to 10^6; finitely many solutions since (2n-19)^2 - (2m)^2 = -35 |
| O08 | olympiad | integer | AIME 2017 I | brute force |
| O09 | olympiad | integer | classical (Josephus) | simulation n<200 against 2(n - 2^k) + 1 |
| O10 | olympiad | integer | classical (Catalan) | brute force n<=6 against the closed form |
| O11 | olympiad | integer | classical | brute force |
| O12 | olympiad | integer | classical | brute force |
| O13 | olympiad | integer | classical | brute force n<=9 against 2^n + 2(-1)^n |
| O14 | olympiad | real | classical inequality | grid check; equality at x = y = z = 1 |
| O15 | olympiad | integer | classical | brute force N<=12 against the chain argument |
| O16 | olympiad | integer | classical (AHSME style) | brute force N<=16 against the residue argument |
| O17 | olympiad | integer | classical (subtraction game) | game-tree computation |
| O18 | olympiad | integer | classical | brute force |
| O19 | olympiad | list | classical (n | 2^n + 1) | brute force |
| O20 | olympiad | integer | classical | Legendre's formula |
| C01 | combinatorial | integer | no-three-in-line problem | CP-SAT found 16; at most 2 points per row gives the bound |
| C02 | combinatorial | integer | Golomb rulers | CP-SAT, proved optimal |
| C03 | combinatorial | boolean | Costas arrays | Welch construction for p = 13, checked |
| C04 | combinatorial | integer | cap sets | CP-SAT found 20; maximum 20 is known (Pellegrino) |
| C05 | combinatorial | integer | corner-free sets (V84-V85, exposed) | CP-SAT, proved optimal; V84 two methods |
| C06 | combinatorial | integer | Zarankiewicz problem | CP-SAT found 21; z(7;2) = 21 is known (projective plane of order 2) |
| C07 | combinatorial | integer | Sidon sets | CP-SAT, proved optimal |
| C08 | combinatorial | integer | eight queens | backtracking count |
| C09 | combinatorial | integer | queen domination | CP-SAT, proved optimal |
| C10 | combinatorial | integer | Groetzsch graph | exhaustive colouring check |
| C11 | combinatorial | integer | covering codes K(6,1) | CP-SAT found 12; K(6,1) = 12 is known |
