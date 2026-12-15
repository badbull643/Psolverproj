# V105 term encoding (track S, literal; written by Claude)
PARAMS = {"top": 26, "at_least_red": 2}
top, at_least_red = param("top"), param("at_least_red")
c, i = var("c"), var("i")
reds = setof(i, integers(1, top), c[i] == "red")
PROBLEM = count(c, colourings(integers(1, top), ["red", "blue"]),
                (card(reds) >= at_least_red) & (maximum(i, reds, i) - minimum(i, reds, i) == card(reds)))
