# V105 term encoding (track S, literal; written by Claude)
PARAMS = {"b": 19, "c": 99}
b, c = param("b"), param("c"); n = var("n")
v = n * n - b * n + c
PROBLEM = total(n, integers(1, None), n, (v >= 0) & (opaque(math.isqrt, v) ** 2 == v))
