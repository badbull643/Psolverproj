# Positive integers less than or equal to 2017 with no digit 0 in their base-three representation.
PARAMS = {"limit": 2017}
KIND = "count"
def OBJECTS(limit): return integers(1, limit)
def ok(n, limit): return not any(c == '0' for c in format(n, 'ternary'))
