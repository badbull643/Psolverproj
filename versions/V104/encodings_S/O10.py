# Strings of 15 opening and 15 closing brackets in which every initial segment has at least as many opening as closing.
PARAMS = {"pairs": 15}
KIND = "count"
def OBJECTS(pairs): return sequences("()", 2 * pairs)
def ok(x, pairs):
    if x.count("(") != pairs: return False
    depth = 0
    for ch in x:
        depth += 1 if ch == "(" else -1
        if depth < 0: return False
    return True
