# V105 term encoding (track S, literal; written by Claude)
PARAMS = {"board": 8}
board = param("board"); S, sq, q = var("S"), var("sq"), var("q")
attack = lambda a, b: (a[0] == b[0]) | (a[1] == b[1]) | (abs(a[0] - b[0]) == abs(a[1] - b[1]))
PROBLEM = minimum(S, subsets(cells(board)), card(S), forall(sq, cells(board), member(sq, S) | exists(q, S, attack(q, sq))))
