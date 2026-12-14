# 2026 people in a circle numbered 1..2026 clockwise; starting with person 2, every second remaining person is removed,
# around and around, until one is left. Which number is left?
PARAMS = {"people": 2026, "every": 2}
KIND = "value"
def value(people, every):
    circle = list(range(1, people + 1)); i = every - 1
    while len(circle) > 1:
        circle.pop(i)
        i = (i + every - 1) % len(circle)
    return circle[0]
