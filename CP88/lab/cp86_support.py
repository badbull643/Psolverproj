"""Unmodified supports function from CP86/bridge.py at local fa301d8."""
def supports(routes):
    """Minimal observed sufficient routes and minimal sets hitting every route."""
    families = set(map(frozenset, routes))
    if not families:
        return set(), set()
    small = {r for r in families if not any(s < r for s in families)}
    cuts = {frozenset()}
    for route in small:
        expanded = {c | {x} for c in cuts for x in route}
        cuts = {c for c in expanded if not any(d < c for d in expanded)}
    return small, cuts

