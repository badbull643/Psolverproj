"""Run the CP88 workspace on CP89 plus direct CP85 and CP88 requests."""
from collections import Counter, defaultdict
from pathlib import Path
import hashlib
import json
import random
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from CP89.run import Workspace, tasks, panels, status
from cp85_worlds import EXAM

MODES = ('off','frozen','isolated','shared')
ORDERS = ('original','shuffle')


def extras(i):
    f = EXAM[i][2]
    yield dict(kind='sequence',prefix=[f(j) for j in range(12)],forecast=5,cap=3000), [f(j) for j in range(12,17)]
    rng = random.Random(9800+i)
    rules = [['a','b'],['b','c'],['c','d']]+[['a','x'+str(j)] for j in range(i+1)]
    rng.shuffle(rules)
    yield dict(kind='equality',start=['f','a'],goal=['f','d'],rules=rules),None
    demo = json.loads((HERE.parent/'CP88/demo.json').read_text())
    rel = next(j for j in demo if j['kind']=='relation')
    rel['facts'].append(['D','s'+str(i),'t'+str(i)])
    rng.shuffle(rel['facts'])
    yield rel,None
    yield dict(kind='compare',left=['f',i,i],right=['f',i,i+1]),None


def corpus(order):
    pairs = list(tasks())
    if order=='shuffle':
        random.Random(801).shuffle(pairs)
    for b,(p,x,y) in enumerate(panels()):
        rows = []
        for f,n,r in pairs[20*b:20*b+20]:
            rows.extend([(f,None),(n,r)])
        for i in range(2*b,2*b+2):
            rows.extend(extras(i))
        yield [(p,(x,y))]
        yield rows


def run(w,blocks):
    counts = defaultdict(Counter)
    families = defaultdict(Counter)
    grades = defaultdict(dict)
    digest = hashlib.sha256()
    for block in blocks:
        truth = {w.enqueue(job):target for job,target in block}
        while w.queue:
            e = w.step()
            digest.update(json.dumps(e,sort_keys=True).encode())
            k,j,s,m = (e[x] for x in ('kind','id','status','metrics'))
            c = counts[k]
            for key in ('tests','cells','cell_reads','work','reflection_work','expansions'):
                c[key] += m.get(key,0)
            c['changed'] += m.get('cp98',{}).get('changed',0)
            if e['parent'] is not None:
                c['child_steps'] += 1
                continue
            if s in ('waiting','continue'):
                continue
            c['requests'] += 1
            target = truth[j]
            if k=='integer':
                program = None if s=='miss' else w.journal[-1].args[-1].args[-1]
                s = status(program,target)
                families[target[0]][s]+=1
            elif k=='sequence' and s=='conjecture':
                s = 'ok' if list(e['answer'])==target else 'wrong'
            elif k=='panel':
                x,y = target
                c['held'] += len(y)
                if s=='verified':
                    c['predictions'] += len(y)
                    c['correct'] += sum(a==b for a,b in zip(w.predict(j,x),y,strict=True))
            grades[k][j] = s
            c[s]+=1
    return dict(kinds={k:+v for k,v in counts.items()},families=dict(families),
                grades={k:[v[i] for i in sorted(v)] for k,v in grades.items()},
                events=digest.hexdigest())


def mixed(mode,order):
    blocks = list(corpus(order))
    w = Workspace(learning=mode,horizon=sum(map(len,blocks)))
    result = run(w,blocks)
    if w.learning:
        result['cost'] = w.learning.lib.cost
        result['banks'] = w.learning.report()
    return result


def transfer():
    pools = defaultdict(list)
    for block in corpus('original'):
        for job,target in block:
            pools[job['kind']].append((job,target))
    kinds = ('fit','separate','integer')
    out = {}
    for source in kinds:
        w = Workspace(learning='shared',horizon=48)
        run(w,[pools[source][:24]])
        wire = w.save()
        out[source] = dict(donor=w.learning.report(),targets={})
        for dest in kinds:
            if source==dest:
                continue
            results = {}
            for arm in ('reset','retained'):
                fork = Workspace.restore(wire)
                if arm=='reset':
                    from CP98.core import Learner
                    fork.learning = Learner(fork.a,'shared',48)
                # Evaluation only. Keep the foreign policy and history fixed.
                # Never export this fork as a resumable training checkpoint.
                bank = fork.learning.begin(dest)
                bank.calibrating = False
                fork.learning.finish = lambda *args: dict(bank.metrics)
                results[arm] = run(fork,[pools[dest][-24:]])
            out[source]['targets'][dest] = results
    return out


if __name__=='__main__':
    for name in sys.argv[1:] or [m+'_'+o for o in ORDERS for m in MODES]+['transfer']:
        start = time.perf_counter()
        result = transfer() if name=='transfer' else mixed(*name.split('_'))
        data = json.dumps(result,sort_keys=True,indent=2)+'\n'
        path = HERE/(name+'.json')
        if path.exists():
            if path.read_text()!=data:
                raise ValueError('reproduction mismatch '+name)
        else:
            path.write_text(data)
        print(name,round(time.perf_counter()-start,2),flush=True)
