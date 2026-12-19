"""Exposed CP85 transfer diagnostic. Run from CP85 after its experiment and revision."""
import sys
from pathlib import Path
from collections import Counter
import json
from bridge import Arena, learn, decide
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'CP85'))
from cp85_experiment import Research, restore, prefix, EXAM, SEEDS, CAP, trial
from cp85_fresh import FRESH
from verify_cp85 import read, forecast, status


def encode(data):
    return sum((x % 2) << i for i,x in enumerate(data))


def compare(seed):
    state = Research.load(read(seed))
    plans = [Research().plan,restore(read('revision')[str(seed)]['chosen'])]
    parents = []
    for m in state.bank:
        parents.append(forecast(m,parents))

    def request(task, j, cap):
        model,cost,_ = trial(prefix(task),state.bank,plans[j],cap)
        return [status(model,parents,task),cost,model]

    evidence, rows = [], []
    for t in EXAM:
        results = [request(t,j,CAP) for j in (0,1)]
        evidence.append([t[1],results])
        rows.append((encode(prefix(t)),*(r[0]=='ok' for r in results),*(r[1] for r in results)))
    yield dict(seed=seed,arm='fit',rows=evidence)
    for arm in ('initial','revised','share','global','basic','generated'):
        a, fit, trace = Arena(), Counter(), []
        if arm in ('initial','revised','share'):
            tree = a.atom(int(arm=='revised'))
        else:
            tree = learn(a,4,rows,2 if arm=='generated' else 0,0 if arm=='global' else 3,fit,trace)
        packed = a.pack(tree)
        tree = Arena().unpack(json.loads(json.dumps(packed)))
        results = []
        for t in FRESH:
            fee = Counter()
            if tree.op=='ask':
                fee['parity'] = 12
                j = decide(tree,encode(prefix(t)),4,fee)
            else:
                j = tree.atom
            charge = sum(fee.values())
            if arm=='share':
                result = request(t,0,CAP//2)
                if result[0]=='miss':
                    j = 1
                    second = request(t,1,CAP//2)
                    second[1] += result[1]
                    result = second
            else:
                result = request(t,j,CAP-charge)
            assert result[1]+charge <= CAP
            results.append([t[1],j,fee,result])
        yield dict(seed=seed,arm=arm,tree=packed,trace=trace,fit=fit,rows=results)


if __name__=='__main__':
    for seed in SEEDS:
        for r in compare(seed):
            print(json.dumps(r,separators=(',',':')),flush=True)
