# Largest number of cells of a 7 x 7 grid with no chosen (x, y), (x + d, y), (x, y + d), d > 0.
PARAMS = {"size": 7}
KIND = "max"
def OBJECTS(size): return subsets(cells(size))
def ok(s, size): return not any((x + d, y) in s and (x, y + d) in s for (x, y) in s for d in range(1, size))
def score(s, size): return len(s)
