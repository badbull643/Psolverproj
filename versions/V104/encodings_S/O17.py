# Players alternately remove 1, 2 or 4 stones; a player who cannot move loses. Count n in 1..100 for which the
# second player has a winning strategy with n stones at the start.
PARAMS = {"limit": 100}
KIND = "count"
MOVES = (1, 2, 4)
def OBJECTS(limit): return integers(1, limit)
def player_to_move_wins(n):
    return any(n >= d and not player_to_move_wins(n - d) for d in MOVES)
def ok(n, limit): return not player_to_move_wins(n)
