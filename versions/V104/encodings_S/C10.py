# 5-cycle v1..v5; add u1..u5 with ui joined to the two cycle neighbours of vi; add w joined to all ui.
# Smallest number of colours for a colouring with joined vertices different.
PARAMS = {"cycle": 5}
KIND = "min"
def graph(cycle):
    V = [("v", i) for i in range(1, cycle + 1)] + [("u", i) for i in range(1, cycle + 1)] + [("w", 0)]
    E = [(("v", i), ("v", i % cycle + 1)) for i in range(1, cycle + 1)]
    E += [(("u", i), ("v", j)) for i in range(1, cycle + 1) for j in ((i - 2) % cycle + 1, i % cycle + 1)]
    E += [(("w", 0), ("u", i)) for i in range(1, cycle + 1)]
    return V, E
def OBJECTS(cycle): return integers(1, None)
def ok(k, cycle):
    V, E = graph(cycle)
    return any(all(c[a] != c[b] for a, b in E) for c in colourings(V, k))
