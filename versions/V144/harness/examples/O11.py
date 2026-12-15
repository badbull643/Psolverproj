# V105 term encoding (track S, literal; written by Claude)
PARAMS = {"divisor": 1001}
divisor = param("divisor"); n = var("n")
PROBLEM = minimum(n, integers(1, None), n, (2 ** n - 1) % divisor == 0)
