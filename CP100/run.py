"""Compare the two selectors on identical trials and in closed-loop runs."""
from collections import Counter
from pathlib import Path
from random import Random
import json
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from CP98.run import Workspace, corpus, run, ORDERS
from CP100.evaluator import Predictive


def summarize(rows):
    c = Counter()
    for r in rows:
        if 'target' not in r:
            c['unfinished'] += 1
            continue
        y = r['target']
        if not y:
            c['conflict' if y is None else 'tie'] += 1
        else:
            c['decisive'] += 1
            c['challenger_better'] += int(y>0)
            c['no_signal'] += int(r['prediction']==0)
            for name,take in [('cp99',r['cp99']),('predictive',r['prediction']>0),
                              ('keep',False)]:
                c[name+'_correct'] += int(take==(y>0))
                c[name+'_adopt'] += int(take)
                c[name+'_good_adopt'] += int(take and y>0)
        if r['deployed']==r['right']:
            delta = r['coverage'],r['saving']
            c['adopted_'+('win' if delta>(0,0) else 'loss' if delta<(0,0) else 'tie')] += 1
    return c


def workload(order):
    blocks = list(corpus(order))
    if order=='remix':
        rng = Random(100203)
        for block in blocks:
            rng.shuffle(block)
    return blocks


def experiment(order,audit):
    blocks = workload(order)
    horizon = sum(map(len,blocks))
    w = Workspace(learning='predictive',horizon=horizon)
    w.learning.audit = audit
    result = run(w,blocks)
    result.update(w.learning.report())
    result['summary'] = summarize(result['predictions'])
    if audit:
        if order in ORDERS:
            reference = json.loads((HERE.parent/'CP99'/(order+'.json')).read_text())
        else:
            reference = run(Workspace(learning='adaptive',horizon=horizon),blocks)
        if result['events']!=reference['events'] or result['grades']!=reference['grades']:
            raise ValueError('prediction changed the CP99 reference path')
    return result


if __name__=='__main__':
    jobs = {mode+'_'+order:(order,mode=='audit')
            for order in (*ORDERS,'remix') for mode in ('audit','live')}
    for name in sys.argv[1:] or jobs:
        start = time.perf_counter()
        result = experiment(*jobs[name])
        wire = json.dumps(result,sort_keys=True,indent=2)+'\n'
        path = HERE/(name+'.json')
        if path.exists():
            if path.read_text()!=wire:
                raise ValueError('reproduction mismatch '+name)
        else:
            path.write_text(wire)
        print(name,round(time.perf_counter()-start,2),result['summary'],flush=True)
