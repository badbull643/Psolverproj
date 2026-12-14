# V105 term encoding (track S, literal; written by Claude)
PARAMS = {"N": 2025}
N = param("N"); pr = var("pr")
PROBLEM = count(pr, tuples(integers(), integers()), pr[0] ** 2 + pr[1] ** 2 == N)
