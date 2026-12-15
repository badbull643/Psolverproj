# V105 term encoding (track S, literal; written by Claude)
PARAMS = {"n": 40}
n = param("n"); S, a = var("S"), var("a")
PROBLEM = count(S, subsets(integers(1, n)), forall(a, S, ~member(a + 1, S)))
