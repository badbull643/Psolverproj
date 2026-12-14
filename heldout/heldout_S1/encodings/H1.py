# Held-out S1, track S (literal translation by Claude, written before the run; engine V107 frozen)
PARAMS = {"limit": 2026}   # the sequence constants live in _F below (the escape hatch)
_memo = {}
def _F(i, ones=2025, la=2025, lb=2026):
    # the sequence exactly as defined: F_0..F_ones are 1, then F_i = F_(i-la) + F_(i-lb)
    if i <= ones: return 1
    if i in _memo: return _memo[i]
    for j in range(max(_memo, default=ones) + 1, i + 1):
        _memo[j] = (_memo[j - la] if j - la > ones else 1) + (_memo[j - lb] if j - lb > ones else 1)
    return _memo[i]
limit = param("limit"); n, k = var("n"), var("k")
PROBLEM = count(n, integers(1, limit - 1), exists(k, integers(1, None), opaque(_F, k) == n))
