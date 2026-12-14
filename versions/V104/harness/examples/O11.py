# Smallest positive integer n such that 2^n - 1 is divisible by 1001.
PARAMS = {"divisor": 1001}
KIND = "min"
def OBJECTS(divisor): return integers(1, None)
def ok(n, divisor): return (2 ** n - 1) % divisor == 0
