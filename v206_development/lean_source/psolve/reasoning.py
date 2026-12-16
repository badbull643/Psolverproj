from fractions import Fraction
import json
from . import terms as TM
def encode(value):
    if isinstance(value, TM.Node):
        return ['term', value.op, [encode(a) for a in value.args]]
    if value is None: return ['none']
    if type(value) in (bool, int, str): return [type(value).__name__, value]
    if isinstance(value, Fraction): return ['fraction', value.numerator, value.denominator]
    if type(value) is tuple: return ['tuple', [encode(a) for a in value]]
    if type(value) is frozenset:
        return ['frozenset', sorted((encode(a) for a in value), key=lambda a: json.dumps(a, sort_keys=True))]
    raise TypeError(f'not a portable proof value: {type(value).__name__}')


def decode(data):
    kind, *p = data
    if kind == 'term': return TM.Node(p[0], *[decode(a) for a in p[1]])
    if kind == 'none': return None
    if kind in ('bool', 'int', 'str'):
        if type(p[0]).__name__ != kind: raise ValueError('literal type mismatch')
        return p[0]
    if kind == 'fraction': return Fraction(*p)
    if kind == 'tuple': return tuple(decode(a) for a in p[0])
    if kind == 'frozenset': return frozenset(decode(a) for a in p[0])
    raise ValueError(f'unknown proof value: {kind}')


def same(a, b):
    """Structural equality (not a claim of mathematical equivalence)."""
    return encode(a) == encode(b)

