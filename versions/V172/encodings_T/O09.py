# V105 term encoding (track S, literal; written by Claude)
PARAMS = {"people": 2026, "every": 2}
def last_left(people, every):
    circle = list(range(1, people + 1)); i = every - 1
    while len(circle) > 1:
        circle.pop(i); i = (i + every - 1) % len(circle)
    return circle[0]
PROBLEM = opaque(last_left, param("people"), param("every"))
