"""Longitudinal counterfactuals. All search, verification and learning stay on."""
from collections import Counter
from copy import deepcopy
from CP99.router import fork, key


def clone(w):
    # Native containers are split by CP99. Deep-copy the full mutable learner,
    # preserving aliases between pending decisions, history, policies and log.
    out = fork(w)
    memo = {id(w.a): w.a}
    memo.update((id(node),node) for node in w.a.rows.values())
    out.learning = deepcopy(w.learning,memo)
    return out


def opposite(w,kind):
    """Intervene once, after a new CP100 choice and before its first use."""
    if kind not in w.learning.pending:
        raise ValueError('expected a pending policy comparison')
    out = clone(w)
    learner = out.learning
    alternative,features,record = learner.pending[kind]
    if record['step']!=len(learner.log) or record['future']:
        raise ValueError('expected fresh decision')
    current = learner.champions[kind]
    if key(current)!=record['deployed'] or key(alternative)==key(current):
        raise ValueError('inconsistent comparison')
    learner.champions[kind] = alternative
    learner.pending[kind] = current,features,record
    record['deployed'] = key(alternative)
    learner.log[-1]['next'] = key(alternative)
    return out


def numbers(obj,path=''):
    if isinstance(obj,int):
        yield path,int(obj)
    elif isinstance(obj,dict):
        for k,v in obj.items():
            yield from numbers(v,path+'.'+k if path else k)


def delta(left,right):
    return {k:right.get(k,0)-left.get(k,0) for k in sorted(set(left)|set(right))
            if right.get(k,0)!=left.get(k,0)}


class Meter:
    """Generic event telemetry. Never read grades or the reference answers."""
    def __init__(self,w,on_step=None):
        self.w = w
        self.on_step = on_step
        self.totals = Counter()

    def __getattr__(self,name):
        return getattr(self.w,name)

    def step(self):
        event = self.w.step()
        m = event['metrics'].copy()
        cp = m['cp98'].copy()
        # Drop identifiers, policies and the router's own predictions.
        cp.pop('route',None)
        m['cp98'] = cp
        m['status'] = {event['status']:1}
        for field,value in numbers(m):
            self.totals[event['kind']+'.'+field] += value
        if self.on_step:
            self.on_step(self,event)
        return event

    def read(self):
        totals = self.totals.copy()
        for kind,bank in self.w.learning.local.banks.items():
            for field,value in bank.activity.items():
                if field not in ('menus','ranked','rank_units','first_changed','changed','checks',
                                 'reads','updates','contrasts','other_kinds','collecting'):
                    totals[kind+'.bank.'+field] = value
        return totals
