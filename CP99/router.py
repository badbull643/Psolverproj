"""Destination-specific tournaments on genuine workspace decisions."""
from collections import Counter, defaultdict
from contextlib import nullcontext
from copy import copy, deepcopy
from dataclasses import dataclass

from CP98.core import Bank, Learner, WINDOW

BATCH = 4
NATIVE = 'native'


def fork(w):
    """Copy mutable search state. Interned B nodes are immutable and shared."""
    out = copy(w)
    out.learning = out.controller = None
    out.queue = w.queue.copy()
    out.journal = w.journal.copy()
    out.session = s = copy(w.session)
    s.todo = s.todo.copy()
    s.events = s.events.copy()
    s.index = {k:v.copy() for k,v in s.index.items()}
    s.compiled = s.compiled.copy()
    out.numbers = copy(w.numbers)
    out.numbers.history = w.numbers.history.copy()
    out.votes = defaultdict(list, {k:v.copy() for k,v in w.votes.items()})
    out.successes = w.successes.copy()
    out.proofs = w.proofs.copy()
    out.series = deepcopy(w.series)
    return out


class Policy:
    """Freeze the program and the feature state that gives it meaning."""
    def __init__(self, source, bank):
        self.source = source
        self.key = source + '@' + str(bank.tick)
        b = self.bank = Bank(bank.lib)
        b.calibrating = False
        b.program = bank.program
        b.labels = bank.labels.copy()
        b.stats = defaultdict(Counter,{k:v.copy() for k,v in bank.stats.items()})
        b.folds = defaultdict(dict,{k:v.copy() for k,v in bank.folds.items()})

    def order(self, items):
        b = self.bank
        b.start(1)
        order,_ = b.menu(items)
        b.pending.clear()
        return order


class Controller:
    """Train the local bank on executed trials only, independently of routing."""
    def __init__(self, a, policy, local=None):
        self.a, self.policy, self.local = a, policy, local
        self.metrics = Counter()

    def monitor(self):
        return self.local.monitor() if self.local else nullcontext()

    def menu(self,items):
        handle = self.local.menu(items)[1] if self.local else None
        order = self.policy.order(items) if self.policy else list(range(len(items)))
        if len(items)>1:
            self.metrics['menus'] += 1
            self.metrics['changed'] += int(order!=list(range(len(items))))
            self.metrics['first_changed'] += int(order[0]!=0)
        return order,handle

    def attempt(self,*args):
        if self.local:
            self.local.attempt(*args)


def key(policy):
    return policy.key if policy else NATIVE


def score(status, stats):
    # Higher coverage first. Only compare work within the same request kind.
    solved = status in ('verified','proved','conjecture')
    work = sum(stats.get(k,0) for k in ('tests','work','reflection_work','expansions'))
    return int(solved),work


@dataclass
class Match:
    left: object
    right: object
    n: int = 0
    coverage: int = 0
    saving: int = 0

    def observe(self, actual, shadow):
        self.n += 1
        self.coverage += shadow[0]-actual[0]
        self.saving += actual[1]-shadow[1]

    def winner(self):
        return self.right if (self.coverage,self.saving)>(0,0) else self.left


class Router:
    mode = 'adaptive'

    def __init__(self,a,horizon,*,train=True):
        self.a, self.horizon = a,horizon
        self.local = Learner(a,'isolated',horizon)
        self.train = train
        self.latest = {}
        self.champions = {}
        self.matches = {}
        self.last = defaultdict(dict)
        self.log = []
        self.routes = defaultdict(Counter)

    def challenge(self,kind):
        if kind in self.matches:
            return self.matches[kind]
        current = self.champions.get(kind)
        candidates = {NATIVE:None, **self.latest}
        options = [s for s,p in candidates.items() if key(p)!=key(current)]
        if not options:
            return None
        # Least recently tested source first, including a native rollback.
        source = min(options,key=lambda s:self.last[kind].get(s,-1))
        return Match(current,candidates[source])

    def prepare(self,w,kind):
        self.match = self.challenge(kind)
        self.shadow = fork(w) if self.match else None
        bank = self.local.begin(kind) if self.train else None
        self.live = Controller(self.a,self.champions.get(kind),bank)
        return self.live

    def complete(self,job,kind,status,stats):
        m = self.match
        active = self.live.policy
        metrics = dict(self.live.metrics)
        entry = dict(kind=kind,job=job.args[0].atom,selected=key(active))
        if metrics.get('menus'):
            self.routes[kind][active.source if active else NATIVE] += 1
            if m:
                shadow = self.shadow
                shadow.controller = Controller(self.a,m.right)
                alt,_,cost,_ = shadow.dispatch(shadow.row(job),job)
                left,right = score(status,stats),score(alt,cost)
                m.observe(left,right)
                self.matches[kind] = m
                entry.update(challenge=key(m.right),actual=left,shadow=right,n=m.n)
                if m.n==BATCH:
                    self.champions[kind] = m.winner()
                    entry.update(next=key(m.winner()),coverage=m.coverage,saving=m.saving)
                    self.last[kind][m.right.source if m.right else NATIVE] = len(self.log)
                    del self.matches[kind]
        self.shadow = None
        if self.train:
            bank = self.local.active
            # CP98 normally counts its own proposed order. Count the deployed one.
            for name in ('changed','first_changed'):
                bank.metrics[name] = metrics.get(name,0)
            metrics = self.local.finish(job,kind,status)
            if bank.tick%WINDOW==0 and bank.program is not self.a.atom('index'):
                self.latest[kind] = Policy(kind,bank)
        self.log.append(entry)
        return dict(metrics,route=entry)

    def snapshot(self):
        if not self.train:
            raise ValueError('evaluation-only router')
        a = self.a
        return a.call('cp99',a.atom(self.mode),a.atom(self.horizon),
                      self.local.snapshot(),a.datum(self.log))

    def report(self):
        return dict(routes=dict(self.routes),decisions=self.log,
                    trials=sum('shadow' in r for r in self.log),
                    switches=sum('next' in r and r['next']!=r['selected'] for r in self.log))
