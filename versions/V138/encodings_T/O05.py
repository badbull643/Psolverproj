# V105 term encoding (track S, literal; written by Claude)
PARAMS = {"rows": 2, "cols": 30}
rows, cols = param("rows"), param("cols")
d, T, x = var("d"), var("T"), var("x")
board = cells(rows, cols)
dominoes = setof(d, tuples(board, board), (d[0] < d[1]) & (abs(d[0][0] - d[1][0]) + abs(d[0][1] - d[1][1]) == 1))
PROBLEM = count(T, subsets(dominoes), forall(x, board, count(d, T, (d[0] == x) | (d[1] == x)) == 1))
