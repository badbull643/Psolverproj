"""Write the V104 development suite: dev/<ID>/statement.md and dev/<ID>/answer.json, plus dev/INDEX.md.
Statements are Claude's own wording. Answers were checked by verification/verify_dev_answers.py and
verification/verify_dev_combinatorial.py. The solver must never read answer.json."""
import json, os, sys
OUT = sys.argv[1]
P = [
 ("O01", "olympiad", "integer", 2600, "BMO1 2026/27 P1 (exposed: used in the BMO1 test)", "brute force n<=11 and exact count at n=26",
  "Each of the numbers 1, 2, ..., 26 is coloured red or blue, with at least two numbers coloured red. A colouring is called snug if the largest red number minus the smallest red number equals the number of red numbers. How many snug colourings are there?"),
 ("O02", "olympiad", "integer", 1026169, "EGMO 2026 P1 (exposed: used in V97)", "brute force for 2x2 and 4x4 boards (1 and 4); official answer 1013^2",
  "Every cell of a 2026 x 2026 board is coloured red or white, and at least one cell is red. Find the largest integer M with this property: whatever the colouring, the board contains a rectangle made of whole cells, with sides along the grid lines, that has at least M cells and contains an odd number of red cells."),
 ("O03", "olympiad", "integer", 1334961, "classical (derangements)", "brute force n<=7 against the closed form",
  "How many permutations of 1, 2, ..., 10 leave no number in its original position?"),
 ("O04", "olympiad", "integer", 267914296, "classical", "brute force n<=14 against the recurrence",
  "How many subsets of {1, 2, ..., 40}, including the empty set, contain no two consecutive integers?"),
 ("O05", "olympiad", "integer", 1346269, "classical", "recurrence",
  "In how many ways can a 2 x 30 rectangle be completely tiled by 1 x 2 dominoes (which may be placed either way round)?"),
 ("O06", "olympiad", "integer", 738, "AIME 2006 I", "brute force",
  "Find the number of ordered pairs (a, b) of positive integers such that a + b = 1000 and neither a nor b has a digit 0."),
 ("O07", "olympiad", "integer", 38, "AIME 1999", "search to 10^6; finitely many solutions since (2n-19)^2 - (2m)^2 = -35",
  "Find the sum of all positive integers n for which n^2 - 19n + 99 is a perfect square."),
 ("O08", "olympiad", "integer", 222, "AIME 2017 I", "brute force",
  "How many positive integers less than or equal to 2017 have a base-three representation containing no digit 0?"),
 ("O09", "olympiad", "integer", 2005, "classical (Josephus)", "simulation n<200 against 2(n - 2^k) + 1",
  "2026 people stand in a circle, numbered 1 to 2026 clockwise. Going clockwise and starting with person 2, every second person still in the circle is removed (so 2, 4, 6, ... go first), and this continues around and around the circle until only one person is left. What is the number of that person?"),
 ("O10", "olympiad", "integer", 9694845, "classical (Catalan)", "brute force n<=6 against the closed form",
  "How many strings made of 15 opening brackets and 15 closing brackets are balanced, meaning that every initial segment of the string contains at least as many opening brackets as closing brackets?"),
 ("O11", "olympiad", "integer", 60, "classical", "brute force",
  "Find the smallest positive integer n such that 2^n - 1 is divisible by 1001."),
 ("O12", "olympiad", "integer", 12, "classical", "brute force",
  "How many ordered pairs of integers (x, y) satisfy x^2 + y^2 = 2025?"),
 ("O13", "olympiad", "integer", 1048578, "classical", "brute force n<=9 against 2^n + 2(-1)^n",
  "The vertices of a 20-gon are labelled 1 to 20 in order around it. Each vertex is coloured with one of 3 colours so that any two vertices joined by a side of the 20-gon get different colours. How many such colourings are there?"),
 ("O14", "olympiad", "real", 3, "classical inequality", "grid check; equality at x = y = z = 1",
  "Find the maximum value of xy + yz + zx over all non-negative real numbers x, y, z with x + y + z = 3."),
 ("O15", "olympiad", "integer", 67, "classical", "brute force N<=12 against the chain argument",
  "What is the largest possible number of elements of a subset of {1, 2, ..., 100} in which no element is twice another element?"),
 ("O16", "olympiad", "integer", 23, "classical (AHSME style)", "brute force N<=16 against the residue argument",
  "What is the largest possible number of elements of a subset of {1, 2, ..., 50} in which no two different elements have a sum divisible by 7?"),
 ("O17", "olympiad", "integer", 33, "classical (subtraction game)", "game-tree computation",
  "Two players take turns removing 1, 2 or 4 stones from a single pile. A player who cannot make a move loses. For how many values of n with 1 <= n <= 100 does the second player have a winning strategy when the pile starts with n stones?"),
 ("O18", "olympiad", "integer", 208, "classical", "brute force",
  "How many non-congruent triangles have positive integer side lengths and perimeter 100?"),
 ("O19", "olympiad", "list", [1, 3, 9, 27, 81, 171, 243, 513, 729], "classical (n | 2^n + 1)", "brute force",
  "Find all positive integers n less than 1000 such that n divides 2^n + 1."),
 ("O20", "olympiad", "integer", 505, "classical", "Legendre's formula",
  "How many zeros does the decimal representation of 2026! end with?"),
 ("C01", "combinatorial", "integer", 16, "no-three-in-line problem", "CP-SAT found 16; at most 2 points per row gives the bound",
  "What is the largest number of points that can be chosen from the 8 x 8 square grid of lattice points so that no three chosen points lie on one straight line?"),
 ("C02", "combinatorial", "integer", 34, "Golomb rulers", "CP-SAT, proved optimal",
  "A Golomb ruler with 8 marks is a set of 8 integers whose pairwise differences are all different. What is the smallest possible difference between the largest and the smallest mark of a Golomb ruler with 8 marks?"),
 ("C03", "combinatorial", "boolean", True, "Costas arrays", "Welch construction for p = 13, checked",
  "Does there exist a 12 x 12 Costas array, that is, an arrangement of 12 dots in a 12 x 12 grid with exactly one dot in each row and each column, such that the displacement vectors between all pairs of dots are different?"),
 ("C04", "combinatorial", "integer", 20, "cap sets", "CP-SAT found 20; maximum 20 is known (Pellegrino)",
  "What is the largest number of points in the set of all 4-tuples with entries 0, 1, 2 (arithmetic mod 3) such that no three different chosen points x, y, z satisfy x + y + z = 0 mod 3 in every coordinate?"),
 ("C05", "combinatorial", "integer", 29, "corner-free sets (V84-V85, exposed)", "CP-SAT, proved optimal; V84 two methods",
  "What is the largest number of cells of a 7 x 7 grid that can be chosen so that no three chosen cells have positions (x, y), (x + d, y) and (x, y + d) with d > 0?"),
 ("C06", "combinatorial", "integer", 21, "Zarankiewicz problem", "CP-SAT found 21; z(7;2) = 21 is known (projective plane of order 2)",
  "What is the largest number of cells of a 7 x 7 grid that can be chosen so that no four chosen cells are the corners of a rectangle whose sides are parallel to the grid?"),
 ("C07", "combinatorial", "integer", 7, "Sidon sets", "CP-SAT, proved optimal",
  "What is the largest size of a subset of {1, 2, ..., 30} in which all the sums a + b, with a and b in the subset and a <= b, are different?"),
 ("C08", "combinatorial", "integer", 92, "eight queens", "backtracking count",
  "In how many ways can 8 queens be placed on an 8 x 8 chessboard so that no two queens attack each other?"),
 ("C09", "combinatorial", "integer", 5, "queen domination", "CP-SAT, proved optimal",
  "What is the smallest number of queens that can be placed on an 8 x 8 chessboard so that every square is either occupied by a queen or attacked by one?"),
 ("C10", "combinatorial", "integer", 4, "Groetzsch graph", "exhaustive colouring check",
  "Take a 5-cycle with vertices v1, v2, v3, v4, v5. Add five new vertices u1, ..., u5, joining each ui to the two neighbours of vi on the cycle, and add one more vertex w joined to all of u1, ..., u5. What is the smallest number of colours needed to colour the vertices of this graph so that every two joined vertices have different colours?"),
 ("C11", "combinatorial", "integer", 12, "covering codes K(6,1)", "CP-SAT found 12; K(6,1) = 12 is known",
  "What is the smallest number of binary strings of length 6 that can be chosen so that every binary string of length 6 differs from at least one chosen string in at most one position?"),
]
assert len({p[0] for p in P}) == len(P) == 31
idx = ["# V104 development suite", "",
       "31 problems used only to build and debug the solver; never used for claims (charter §5). Statements are in Claude's own wording.",
       "**The solver must never read `answer.json`.** Answers were checked independently by the scripts in `verification/`.", "",
       "| ID | Domain | Answer type | Source | How the answer was checked |", "|---|---|---|---|---|"]
for pid, dom, typ, ans, src, how, st in P:
    d = os.path.join(OUT, pid); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'statement.md'), 'w').write(st + '\n')
    json.dump(dict(id=pid, answer=ans, type=typ, source=src, checked_by=how), open(os.path.join(d, 'answer.json'), 'w'), indent=1)
    idx.append(f"| {pid} | {dom} | {typ} | {src} | {how} |")
open(os.path.join(OUT, 'INDEX.md'), 'w').write('\n'.join(idx) + '\n')
print(len(P), 'problems written to', OUT)
