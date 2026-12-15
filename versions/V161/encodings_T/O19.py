# V105 term encoding (track S, literal; written by Claude)
PARAMS = {"limit": 1000}
limit = param("limit"); n = var("n")
PROBLEM = setof(n, integers(1, limit - 1), (2 ** n + 1) % n == 0)
