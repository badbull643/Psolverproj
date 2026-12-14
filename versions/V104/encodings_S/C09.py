# Smallest number of queens on an 8 x 8 board so that every square is occupied or attacked.
PARAMS = {"board": 8}
KIND = "min"
def OBJECTS(board): return subsets(cells(board))
def attack(a, b): return a[0] == b[0] or a[1] == b[1] or abs(a[0] - b[0]) == abs(a[1] - b[1])
def ok(s, board): return all(sq in s or any(attack(q, sq) for q in s) for sq in cells(board))
def score(s, board): return len(s)
