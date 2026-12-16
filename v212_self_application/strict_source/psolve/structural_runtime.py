"""Representation-only optimization around the byte-identical V210 Arena.
Reuse its portable wire for the same immutable root; do not amortize math work.
"""
from collections import OrderedDict
from .base_objects import Arena
class RuntimeArena(Arena):
    def __init__(self,m=None):
        super().__init__(m)
        self.wires=OrderedDict()
        self.heads={}
        self.frozen_export=False
    def pack(self,b):
        if self.m is None or self.frozen_export:return super().pack(b)
        if b in self.wires:
            self.pay('B_export_cache')
            self.wires.move_to_end(b)
            return self.wires[b]
        w=super().pack(b)
        # Bound retained wire bytes approximately by number of distinct nodes.
        if len(w['nodes'])<=256:
            self.wires[b]=w
            if len(self.wires)>2048:self.wires.popitem(last=False)
        return w

    def cache_state(self):
        return self.call('runtime/cache',self.seq(*self.wires),self.seq(*(self.seq(self.symbol(k),v) for k,v in self.heads.items())))
    def restore_cache(self,state):
        from .base_objects import need
        wires,heads=need(state,'runtime/cache',2)
        if len(wires.args)>2048:raise ValueError('wire cache cap')
        self.wires=OrderedDict((x,super(RuntimeArena,self).pack(x)) for x in wires.args)
        self.heads={q.args[0].atom:q.args[1] for q in heads.args}
