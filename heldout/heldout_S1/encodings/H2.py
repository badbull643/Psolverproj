# Held-out S1, track S (literal translation by Claude, written before the run; engine V107 frozen)
PARAMS = {"floor": 1}
floor_ = param("floor"); a, b = var("a"), var("b")
PROBLEM = minimum(b, integers(floor_ + 1, None), b, exists(a, integers(floor_ + 1, None), (a + b ** 2) % (a ** 2) == 0))
