"""Online program discovery with delayed paired outcomes."""
from collections import Counter, defaultdict, deque
from random import Random

from CP99.router import BATCH, Controller, Router, fork, key, score
from CP98.core import evolve, classes


def sign(n):
    return (n>0)-(n<0)


def dominance(coverage,saving):
    """Only learn from unambiguous improvements. No exchange rate for solves."""
    if coverage*saving<0:
        return None
    return sign(coverage or saving)


class History:
    def __init__(self):
        self.rows = defaultdict(lambda:deque(maxlen=16))

    def observe(self,kind,policy,outcome,metrics):
        # Version-local observations plus the source's earlier versions.
        row = dict(success=outcome[0],work=outcome[1],
                   **{k:metrics.get(k,0) for k in ('menus','changed','first_changed')})
        source = policy.source if policy else 'native'
        for name in (('version',key(policy)),('source',source)):
            self.rows[kind,name].append(row)

    def features(self,kind,policy):
        source = policy.source if policy else 'native'
        env = dict(local=int(source==kind),native=int(policy is None),
                   size=classes.size(policy.bank.program) if policy else 1)
        for scope,name in (('version',key(policy)),('source',source)):
            rows = list(self.rows[kind,(scope,name)])
            env[scope+'_count'] = len(rows)
            for n in (1,2,4,8,16):
                if scope=='version' and n>BATCH:
                    continue
                for k in rows[-1]:
                    values = [r[k] for r in rows[-n:]]
                    for op in ((sum,) if n==1 else (sum,min,max)):
                        env[f'{scope}_{n}_{k}_{op.__name__}'] = op(values)
        return env


class Search:
    """CP90 expressions compete on completed predictions, never open ones."""
    def __init__(self,a):
        self.a = a
        self.examples = deque(maxlen=64)
        self.best = a.atom(0)
        self.polarity = 1
        self.editor = evolve.initial(a)[1]
        self.count = self.proposals = 0
        self.rng = Random(100001)

    @staticmethod
    def compare(p,rows):
        left,right = rows
        return sign(evolve.evaluate(p,right)-evolve.evaluate(p,left))

    def predict(self,rows):
        return self.polarity*self.compare(self.best,rows)

    def learn(self,rows,target):
        if not target:
            return
        self.examples.append((rows,target))
        self.count += 1
        fields = tuple(rows[0])
        scores = {}
        def assess(p):
            if p not in scores:
                agreement = sum(y*self.compare(p,x) for x,y in self.examples)
                scores[p] = abs(agreement),-classes.size(p),sign(agreement) or 1
            return scores[p][:2]
        # Each variable competes in both directions. Then synthesize composites.
        pool = list(dict.fromkeys([self.best,self.a.atom(0)]+[self.a.atom(k) for k in fields]))
        for _ in range(3):
            parents = sorted(pool,key=assess,reverse=True)[:8]
            pool = parents.copy()
            for parent in parents:
                for _ in range(6):
                    draws = tuple(self.rng.getrandbits(24) for _ in range(4))
                    pool.append(evolve.edit(self.a,self.editor,parent,draws,fields))
        self.best = max(pool,key=assess)
        self.polarity = scores[self.best][-1]
        self.proposals += len(scores)


class Predictive(Router):
    mode = 'predictive'

    def __init__(self,a,horizon,*,audit=False,train=True):
        super().__init__(a,horizon,train=train)
        self.audit = audit
        self.search = Search(a)
        self.history = History()
        self.pending = {}
        self.predictions = []
        self.cost = defaultdict(Counter)

    def prepare(self,w,kind):
        self.before = fork(w) if kind in self.pending else None
        return super().prepare(w,kind)

    def settle(self,kind,job,actual):
        # The old pair remains frozen. Replay whichever policy is not live.
        old,rows,record = self.pending[kind]
        twin = self.before
        twin.controller = Controller(self.a,old)
        status,_,stats,_ = twin.dispatch(twin.row(job),job)
        other = score(status,stats)
        self.cost[kind]['followup_work'] += other[1]
        self.cost[kind]['followups'] += 1
        if key(self.live.policy)!=record['deployed']:
            raise ValueError('policy changed during prediction window')
        left,right = (actual,other) if record['deployed']==record['left'] else (other,actual)
        record['future'].append((left,right))
        if len(record['future'])==BATCH:
            coverage = sum(r[0]-l[0] for l,r in record['future'])
            saving = sum(l[1]-r[1] for l,r in record['future'])
            label = dominance(coverage,saving)
            record.update(end=len(self.log),coverage=coverage,saving=saving,target=label)
            self.search.learn(rows,label)
            del self.pending[kind]

    def complete(self,job,kind,status,stats):
        shadow = self.shadow
        m = self.match
        metrics = super().complete(job,kind,status,stats)
        entry = metrics['route']
        if metrics.get('menus') and kind in self.pending:
            self.settle(kind,job,score(status,stats))
        self.before = None
        if 'shadow' not in entry:
            return metrics
        self.cost[kind]['challenge_work'] += entry['shadow'][1]
        self.history.observe(kind,m.left,entry['actual'],self.live.metrics)
        self.history.observe(kind,m.right,entry['shadow'],shadow.controller.metrics)
        if 'next' in entry:
            if kind in self.pending:
                raise ValueError('overlapping prediction windows')
            rows = tuple(self.history.features(kind,p) for p in (m.left,m.right))
            prediction = self.search.predict(rows)
            # In the audit, preserve every CP99 decision and its journal exactly.
            baseline = entry['next']==key(m.right)
            take = baseline if self.audit else prediction>0
            winner,other = (m.right,m.left) if take else (m.left,m.right)
            self.champions[kind] = winner
            frozen = dict(step=len(self.log),kind=kind,left=key(m.left),right=key(m.right),
                          cp99=baseline,prediction=prediction,deployed=key(winner),
                          examples=self.search.count,program=classes.raw(self.search.best),
                          polarity=self.search.polarity)
            if not self.audit:
                entry.update(next=key(winner),prediction=prediction,examples=self.search.count)
            record = dict(frozen,future=[])
            self.predictions.append(record)
            self.pending[kind] = other,rows,record
        return metrics

    def snapshot(self):
        if self.audit or not self.train:
            raise ValueError('evaluation-only predictor')
        a = self.a
        return a.call('cp100',a.atom(self.mode),a.atom(self.horizon),
                      super().snapshot(),a.datum(self.predictions),self.search.best,
                      a.atom(self.search.polarity),a.atom(self.search.proposals))

    def report(self):
        return dict(predictions=self.predictions,proposals=self.search.proposals,
                    examples=self.search.count,cost=dict(self.cost),
                    switches=sum(p['deployed']==p['right'] for p in self.predictions))
