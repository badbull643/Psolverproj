"""Compare each promoted policy against its predecessor on later decisions."""
from collections import Counter
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from CP98.run import Workspace, corpus, run, ORDERS
from CP99.router import Router, Controller, fork, score, BATCH


class Audit(Router):
    def __init__(self,a,horizon):
        super().__init__(a,horizon)
        self.watch = {}
        self.followup = []

    def prepare(self,w,kind):
        self.before = fork(w) if kind in self.watch else None
        return super().prepare(w,kind)

    def complete(self,job,kind,status,stats):
        incumbent = self.live.policy
        metrics = super().complete(job,kind,status,stats)
        r = metrics['route']
        if self.before and metrics.get('menus'):
            former,record = self.watch[kind]
            trial = self.before
            trial.controller = Controller(self.a,former)
            outcome,_,work,_ = trial.dispatch(trial.row(job),job)
            actual,old = score(status,stats),score(outcome,work)
            record['coverage'] += actual[0]-old[0]
            record['saving'] += old[1]-actual[1]
            record['n'] += 1
            if record['n']==BATCH:
                del self.watch[kind]
        if 'next' in r and r['next']!=r['selected']:
            if kind in self.watch:
                raise ValueError('overlapping audit windows')
            record = dict(kind=kind,step=len(self.log),previous=r['selected'],
                          promoted=r['next'],coverage=0,saving=0,n=0)
            self.watch[kind] = incumbent,record
            self.followup.append(record)
        return metrics


def audit(order):
    blocks = list(corpus(order))
    w = Workspace()
    w.learning = Audit(w.a,sum(map(len,blocks)))
    result = run(w,blocks)
    saved = json.loads((HERE/(order+'.json')).read_text())
    if result['events']!=saved['events'] or result['grades']!=saved['grades']:
        raise ValueError('audit changed live execution')
    counts = Counter()
    for r in w.learning.followup:
        delta = (r['coverage'],r['saving'])
        outcome = 'win' if delta>(0,0) else 'loss' if delta<(0,0) else 'tie'
        counts[outcome if r['n']==BATCH else 'incomplete'] += 1
    print(order,counts,flush=True)
    return dict(counts=counts,windows=w.learning.followup)


if __name__=='__main__':
    results = {k:audit(k) for k in ORDERS}
    path = HERE/'audit.json'
    data = json.dumps(results,sort_keys=True,indent=2)+'\n'
    if path.exists() and path.read_text()!=data:
        raise ValueError('audit mismatch')
    path.write_text(data)
