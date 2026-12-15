"""V139 opt-in execution-local sharing and bounded memoization.

No cache stores proof acceptance or branch result. Scope ends with one
runner call. Keys retain exact certificate text, or exact term syntax and
live index identity/version. Internally created terms/metadata are treated
read-only; historic mutable trace rows are not touched by continuation.
"""
from collections import OrderedDict,Counter
from contextvars import ContextVar
from contextlib import contextmanager
_SCOPE=ContextVar('incremental_scope',default=None)
MODES=('legacy','shared','cached','combined')
CAP=2048

class Scope:
    def __init__(self,mode):
        if mode not in MODES:raise ValueError('unknown incremental mode')
        self.mode=mode;self.shared=mode in ('shared','combined');self.cached=mode in ('cached','combined')
        self.cache=OrderedDict();self.stats=Counter()
    def memo(self,kind,key,make):
        k=(kind,key)
        if k in self.cache:
            self.stats[kind+'_hits']+=1;self.cache.move_to_end(k);return self.cache[k]
        self.stats[kind+'_misses']+=1;v=make();self.cache[k]=v
        if len(self.cache)>CAP:self.cache.popitem(last=False);self.stats['evictions']+=1
        self.stats['peak_entries']=max(self.stats['peak_entries'],len(self.cache))
        return v

def current():return _SCOPE.get()

@contextmanager
def scope(mode='legacy'):
    s=Scope(mode);token=_SCOPE.set(s)
    try:yield s
    finally:_SCOPE.reset(token)

def metadata(kind,certificate,make):
    s=current()
    return s.memo(kind,certificate,make) if s is not None and s.cached else make()
