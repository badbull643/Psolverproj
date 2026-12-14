# Positive integers <= 2017 whose base-three representation has no digit 0.
PARAMS = {"limit": 2017, "base": 3}
KIND = "count"
def OBJECTS(limit, base): return integers(1, limit)
def ok(n, limit, base):
    while n > 0:
        if n % base == 0: return False
        n //= base
    return True
