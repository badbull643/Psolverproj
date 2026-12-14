# Vertices of a 20-gon labelled 1..20 around it, each coloured with one of 3 colours, vertices joined by a side differ.
PARAMS = {"vertices": 20, "colours": 3}
KIND = "count"
def OBJECTS(vertices, colours): return colourings(range(1, vertices + 1), colours)
def ok(x, vertices, colours): return all(x[i] != x[i % vertices + 1] for i in range(1, vertices + 1))
