# Ways to place 8 queens on an 8 x 8 board with no two attacking each other.
PARAMS = {"board": 8, "queens": 8}
KIND = "count"
def OBJECTS(board, queens): return subsets(cells(board), queens)
def attack(a, b): return a[0] == b[0] or a[1] == b[1] or abs(a[0] - b[0]) == abs(a[1] - b[1])
def ok(s, board, queens): return not any(attack(a, b) for a in s for b in s if a < b)
