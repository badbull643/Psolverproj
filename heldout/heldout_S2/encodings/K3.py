# Held-out S2, track S (literal; engine V110 frozen). HMMT Nov 2026 Theme 7.
# Each soldier points left (-1) or right (+1) at a neighbour; the end soldiers have one neighbour each. All valid
# pointings are equally likely, so the probability is (number with exactly 3 mutual pairs) / (number of pointings).
PARAMS = {"soldiers": 10, "pairs": 3}
n, k = param("soldiers"), param("pairs"); s, i = var("s"), var("i")
valid = (s[0] == 1) & (s[n - 1] == -1)
mutual = count(i, integers(0, n - 2), (s[i] == 1) & (s[i + 1] == -1))
PROBLEM = count(s, sequences([-1, 1], n), valid & (mutual == k)) / count(s, sequences([-1, 1], n), valid)
