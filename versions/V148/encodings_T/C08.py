# V105 term encoding (track S, literal; written by Claude)
PARAMS = {"board": 8, "queens": 8}
board, queens = param("board"), param("queens"); S, a, b = var("S"), var("a"), var("b")
attack = lambda a, b: (a[0] == b[0]) | (a[1] == b[1]) | (abs(a[0] - b[0]) == abs(a[1] - b[1]))
PROBLEM = count(S, subsets(cells(board), queens), forall(a, S, forall(b, S, (a == b) | ~attack(a, b))))
