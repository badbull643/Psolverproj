"""Learn signed consequence models without a predefined list of useful outputs."""
from collections import Counter
from random import Random
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from CP101.run import write, ORDERS101
from CP100.evaluator import sign
from CP98.core import evolve, classes
from psolver import lab


def load(name):
    return json.loads((HERE/(name+'.json')).read_text())['records']


def hits(predicted,actual):
    return sum(p==y for p,y in zip(predicted,actual,strict=True))


def labels(rows,field):
    return [sign(row['later'].get(field,0)) for row in rows]


def forecast(program,polarity,inputs):
    return [polarity*sign(evolve.evaluate(program,Counter(x))) for x in inputs]


def fit(a,rows):
    """Propose formulas using only the first order. No hidden grades are inputs."""
    rng = Random(101001)
    fields = sorted({k for row in rows for k in row['early']})
    outputs = sorted({k for row in rows for k in row['later']})
    inputs = [row['early'] for row in rows]
    editor = evolve.initial(a)[1]
    cache = {}
    def predictions(p):
        if p not in cache:
            cache[p] = forecast(p,1,inputs)
        return cache[p]
    models = {}
    for target in outputs:
        y = labels(rows,target)
        # Compare with the best constant using training frequencies only.
        default = max((0,-1,1),key=y.count)
        def merit(p):
            v = predictions(p)
            return max(hits(v,y),hits([-i for i in v],y)),-classes.size(p)
        pool = [a.atom(k) for k in fields]
        for _ in range(3):
            parents = sorted(dict.fromkeys(pool),key=merit,reverse=True)[:8]
            pool = parents.copy()
            for p in parents:
                for _ in range(8):
                    draws = tuple(rng.getrandbits(24) for _ in range(4))
                    pool.append(evolve.edit(a,editor,p,draws,fields))
        p = max(pool,key=merit)
        v = predictions(p)
        polarity = 1 if hits(v,y)>=hits([-i for i in v],y) else -1
        models[target] = dict(program=a.pack(p),polarity=polarity,default=default,
                              train_gain=merit(p)[0]-y.count(default))
    return models,dict(fields=len(fields),outputs=len(outputs),expressions=len(cache))


def predict(a,models,inputs):
    # This interface takes only early observations from the new order.
    return {k:forecast(a.unpack(m['program']),m['polarity'],inputs) for k,m in models.items()}


def evaluate(models,predictions,rows):
    report = {}
    for k,m in models.items():
        y = labels(rows,k)
        v = predictions[k]
        correct = hits(v,y)
        report[k] = dict(correct=correct,constant=y.count(m['default']),unchanged=y.count(0),
                         positive=y.count(1),negative=y.count(-1),
                         gain=correct-y.count(m['default']),
                         right_direction=sum(i==j!=0 for i,j in zip(v,y)),
                         predicted_changes=sum(i!=0 for i in v))
    return report


def select(a,train,validation):
    models,counts = fit(a,train)
    predictions = predict(a,models,[row['early'] for row in validation])
    checked = evaluate(models,predictions,validation)
    selected = {k:m for k,m in models.items() if m['train_gain']>0 and checked[k]['gain']>0
                and checked[k]['correct']>checked[k]['unchanged']}
    return selected,counts,checked


def external(row):
    # Grading only. Keep different units separate. Include cross-kind changes.
    diff = {}
    changes = {}
    for k,before in row['base'].items():
        after = row['alt'][k]
        changes[k] = sum(x!=y for x,y in zip(before,after,strict=True))
        if k not in ('panel','compare'):
            diff[k] = sum(x in ('ok','verified','proved') for x in after)-sum(
                x in ('ok','verified','proved') for x in before)
    diff['panel_labels'] = row['panel'][1]-row['panel'][0]
    return dict(step=row['step'],kind=row['kind'],grade_changes=+Counter(changes),
                correct_delta={k:v for k,v in diff.items() if v})


def main():
    a = lab.Arena()
    train,validation = map(load,ORDERS101[:2])
    models,counts,checked = select(a,train,validation)
    # Save the complete selection before opening the test order.
    write('model',dict(models=models,search=counts,validation=checked))
    test = load('remix')
    predictions = predict(a,models,[r['early'] for r in test])
    write('forecasts',predictions)
    results = evaluate(models,predictions,test)
    allrows = dict(zip(ORDERS101,(train,validation,test)))
    report = dict(test=results,external={k:[external(r) for r in rows] for k,rows in allrows.items()})
    write('results',report)
    print(counts,'retained',len(models),'test gains',Counter(sign(r['gain']) for r in results.values()))


if __name__=='__main__':
    main()
