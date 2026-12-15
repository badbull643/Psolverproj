# V105 term encoding (track S, literal; written by Claude)
PARAMS = {"N": 50, "m": 7}
N, m = param("N"), param("m"); S, a, b = var("S"), var("a"), var("b")
PROBLEM = maximum(S, subsets(integers(1, N)), card(S), forall(a, S, forall(b, S, (a == b) | ((a + b) % m != 0))))
