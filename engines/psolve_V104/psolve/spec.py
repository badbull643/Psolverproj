"""Load and check an encoding (the single problem format).

An encoding is a Python file defining:
  PARAMS   dict of every constant in the statement, by name
  KIND     'count' | 'max' | 'min' | 'exists' | 'all' | 'sum' | 'value'
  OBJECTS(**PARAMS)       -> a typed space (from psolve.spaces), not needed for KIND 'value'
  ok(x, **PARAMS)         -> bool, the condition as stated (default: always true)
  score(x, **PARAMS)      -> number, for 'max' / 'min' (default: x itself)
  value(**PARAMS)         -> the answer, for KIND 'value' (a direct literal computation)
  OUTSIDE = 'reason'      optional: the translator could not write the problem literally in this format
"""
import os, sys
if hasattr(sys, 'set_int_max_str_digits'): sys.set_int_max_str_digits(0)   # literal encodings may print huge integers
from .spaces import VOCABULARY, Space

KINDS = ('count', 'max', 'min', 'exists', 'all', 'sum', 'value')

class Spec:
    def __init__(self, path):
        self.path = path; self.text = open(path, encoding='utf-8').read()
        g = dict(VOCABULARY); g['__name__'] = 'encoding'
        exec(compile(self.text, path, 'exec'), g)
        self.g = g
        self.outside = g.get('OUTSIDE')
        self.params = dict(g.get('PARAMS', {}))
        self.kind = g.get('KIND')
        self.objects = g.get('OBJECTS'); self.ok = g.get('ok'); self.score = g.get('score'); self.value = g.get('value')
        self.name = os.path.splitext(os.path.basename(path))[0]

    def problems(self):
        """Return a list of format errors (empty if the encoding is usable)."""
        if self.outside: return []
        e = []
        if self.kind not in KINDS: e.append(f'KIND must be one of {KINDS}')
        if self.kind == 'value':
            if not callable(self.value): e.append("KIND 'value' needs value(**PARAMS)")
        else:
            if not callable(self.objects): e.append('OBJECTS(**PARAMS) must be defined')
        return e

    def space(self, P):
        S = self.objects(**P)
        if not isinstance(S, Space): raise TypeError('OBJECTS must return a space built with the typed constructors')
        return S
    def holds(self, x, P): return True if self.ok is None else bool(self.ok(x, **P))
    def val(self, x, P): return x if self.score is None else self.score(x, **P)
    def numeric_params(self): return [k for k, v in self.params.items() if isinstance(v, int) and not isinstance(v, bool)]
