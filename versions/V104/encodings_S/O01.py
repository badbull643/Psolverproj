# Each of 1..26 is red or blue, at least two red; snug if largest red - smallest red = number of reds. Count snug colourings.
PARAMS = {"top": 26, "at_least_red": 2}
KIND = "count"
def OBJECTS(top, at_least_red): return colourings(range(1, top + 1), ["red", "blue"])
def ok(x, top, at_least_red):
    reds = [i for i in x if x[i] == "red"]
    return len(reds) >= at_least_red and max(reds) - min(reds) == len(reds)
