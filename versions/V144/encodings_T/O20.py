# V105 term encoding (track S, literal; written by Claude)
PARAMS = {"n": 2026}
def trailing_zeros(x):
    s = str(x); return len(s) - len(s.rstrip("0"))
PROBLEM = opaque(trailing_zeros, opaque(math.factorial, param("n")))
