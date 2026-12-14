# V105 term encoding (track S, literal; written by Claude)
PARAMS = {"n": 10}
n = param("n"); p, i = var("p"), var("i")
PROBLEM = count(p, permutations(integers(1, n)), forall(i, integers(1, n), p[i - 1] != i))
