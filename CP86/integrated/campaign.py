"""Persistent B campaign. No domain labels or external scorers in this module."""
from collections import defaultdict
from engine import Arena, goal, acquire, Search

ARMS = ('fifo','plain','shared','rules','policy','both')


class Campaign:
    def __init__(self,a=None):
        self.a = a or Arena()
        self.history = []
        self.library = self.a.seq()
        self.default = self.a.call('arg',self.a.atom(0))
        self.method = self.default
        self.reflection = self.a.atom(None)
        self.selected = 'shared'

    def solve(self,task,cap=1600,arm=None,learner=None):
        arm = arm or self.selected
        if arm not in ARMS:
            raise ValueError('unknown arm')
        lib = self.library if arm in ('rules','both') else self.a.seq()
        method = self.method if arm in ('policy','both') else self.default
        s = Search(self.a,task,lib,method,arm if arm in ('fifo','plain') else 'shared',cap)
        s.learner=learner
        s.solve()
        return s

    def train(self,tasks,cap=1600):
        if self.history:
            raise ValueError('start a new campaign to refit')
        solved=[]
        labels=defaultdict(list)
        for t in tasks:
            s=self.solve(t,cap,'shared')
            self.history.append(s.receipt())
            if s.answer is not None:
                solved.append((t,s.answer))
            for f,y in s.reflections():
                labels[f].append(y)
        self.library=acquire(self.a,solved)
        self.reflect(labels,cap)

    def reflect(self,labels,cap):
        # Keep the votes. Split ties are unresolved, never added as both labels.
        observations=[(f,int(sum(v)*2>len(v))) for f,v in labels.items()
                      if 2*sum(v)!=len(v)]
        if observations and len(set(y for f,y in observations))==2:
            features,values=zip(*observations)
            task=goal(self.a,features,values)
            # Reuse the same solver and acquired constructions on a question
            # generated from the engine's own work. Partial fit is a heuristic.
            s=self.solve(task,cap,'rules')
            if s.best[1] is not None:
                self.method=s.best[1]
            self.reflection=self.a.call('reflection',self.a.datum(list(labels.items())),
                                        s.receipt(),self.a.atom(s.best[0]))
        else:
            self.reflection=self.a.call('insufficient',self.a.datum(list(labels.items())))

    def save(self):
        a=self.a
        return a.pack(a.call('state',a.seq(*self.history),self.library,self.method,
                             self.reflection,a.atom(self.selected)))

    @classmethod
    def load(cls,wire):
        obj=cls()
        root=obj.a.unpack(wire)
        if root.op!='state':
            raise ValueError('expected state')
        records,obj.library,obj.method,obj.reflection,selected=root.args
        obj.history=list(records.args)
        obj.selected=selected.atom
        if obj.selected not in ARMS:
            raise ValueError('invalid arm')
        return obj
