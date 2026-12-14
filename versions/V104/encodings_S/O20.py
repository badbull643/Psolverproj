# How many zeros does the decimal representation of 2026! end with?
PARAMS = {"n": 2026}
KIND = "value"
def value(n):
    s = str(math.factorial(n))
    return len(s) - len(s.rstrip("0"))
