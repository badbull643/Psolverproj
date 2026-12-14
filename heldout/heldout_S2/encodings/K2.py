# Held-out S2, track S (literal; engine V110 frozen). HMMT Nov 2026 Theme 2.
PARAMS = {"g1": 102, "g2": 103, "g3": 100}
g1, g2, g3 = param("g1"), param("g2"), param("g3"); v = var("v")
PROBLEM = minimum(v, tuples(integers(0, None), integers(0, None)), v[0] + v[1],
                  (v[0] % g1 == 0) & (v[1] % g2 == 0) & ((v[0] + v[1]) % g3 == 0) & (v[0] + v[1] > 0))
