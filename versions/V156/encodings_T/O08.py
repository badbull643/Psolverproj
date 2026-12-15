# V105 term encoding (track S, literal; written by Claude)
PARAMS = {"limit": 2017, "base": 3}
limit, base = param("limit"), param("base"); n, k = var("n"), var("k")
PROBLEM = count(n, integers(1, limit), forall(k, integers(0, n), (n // base ** k == 0) | ((n // base ** k) % base != 0)))
