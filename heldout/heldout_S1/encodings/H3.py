# Held-out S1, track S (literal translation by Claude, written before the run; engine V107 frozen)
PARAMS = {"balls": 8}
balls = param("balls"); p, i = var("p"), var("i")
PROBLEM = count(p, permutations(integers(1, balls)), count(i, integers(1, balls), p[i - 1] > i) == 1)
