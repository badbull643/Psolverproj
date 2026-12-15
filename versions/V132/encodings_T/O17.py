# V105 term encoding (track S, literal; written by Claude)
PARAMS = {"limit": 100}
MOVES = (1, 2, 4)
def player_to_move_wins(n): return any(n >= d and not player_to_move_wins(n - d) for d in MOVES)
limit = param("limit"); n = var("n")
PROBLEM = count(n, integers(1, limit), ~opaque(player_to_move_wins, n))
