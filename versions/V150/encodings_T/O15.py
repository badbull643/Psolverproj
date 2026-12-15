# V105 term encoding (track S, literal; written by Claude)
PARAMS = {"N": 100, "factor": 2}
N, factor = param("N"), param("factor"); S, a = var("S"), var("a")
PROBLEM = maximum(S, subsets(integers(1, N)), card(S), forall(a, S, ~member(factor * a, S)))
