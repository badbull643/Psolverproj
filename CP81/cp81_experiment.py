from psolve import b_laboratory as L, base_engine as B, base_objects as O
from psolve import universal_discovery as U, scoped_proof as C
from psolve.program_kernel import Invalid


def task(a,expr):
    mission=dict(kind='evaluate',schema='psolver-v185',parameters={},
                 term=f'exists(x,integers(0,1000),{expr})')
    q=B.mission_task(a,mission)
    return C.task(a,B.freeze_params(a,q.args[0],a.value(q.args[1])))


import json
import hashlib
import random
from pathlib import Path
from collections import Counter

ROOT=Path(__file__).resolve().parent
MODES=['raw','cold','passive','once','unguided','fixed','full']
CAP=260000
FILES=['cp81_experiment.py','full_engine/psolve/b_laboratory.py','full_engine/psolve/scoped_proof.py']


def digest(name):
    return hashlib.sha256((ROOT/name).read_bytes()).hexdigest()


def panels(seed):
    rng=random.Random(seed)
    # Make the equations first, discard construction witnesses before solving.
    cases=[]
    for i in range(3):
        x,k,b,h=rng.sample(range(11,89),4)
        def add(domain,expr,y):
            cases.append((domain,f'{expr}=={y}'))
        add('linear',f'{k}*x+{b}',k*x+b)
        add('geometry',f'2*(x+{k})+2*x',4*x+2*k)
        add('counting',f'{k}*x+{b}*(100-x)',k*x+b*(100-x))
        add('rational',f'1/({b}*x+{h})',f'1/{b*x+h}')
        add('parallel rates',f'{k}+1/({b}*x+{h})',f'{k}+1/{b*x+h}')
        add('nested ratio',f'1/({k}+1/({b}*x+{h}))',f'1/({k}+1/{b*x+h})')
    # Distinct statements with accidental short solutions.
    aliases=[('ambiguous','7*x+4==18'),('ambiguous','1/(5*x+2)==1/17')]
    stress=[('quadratic','x*x+19==1388'),('product','(x+11)*(x+5)==775'),
            ('singular','1/x==1/41'),('nonintegral','8*x+5==42')]
    # Hold the final iteration out of the acquisition phase.
    hold=cases[-6:]+stress
    train=cases[:-6]
    shuffled=train.copy()
    rng.shuffle(shuffled)
    return [('ordered',train,hold),('shuffled',shuffled,hold),('ambiguous',aliases+train,hold)]


def freeze():
    hashes={f:digest(f) for f in FILES}
    seed=0x69a52192125e  # same draw as the pilot, now isolate all evaluation state
    return dict(hashes=hashes,seed=seed,panels=panels(seed),cap=CAP,modes=MODES)


def execute(mode,train,test):
    m=U.Meter(100000000)
    a=O.Arena(m)
    lab=L.Lab(a,m,mode)
    rows=[]
    for i,(domain,statement) in enumerate(train+test):
        learn=i<len(train)
        start=m.paid
        m.cap=start+CAP
        old=m.count.copy()
        e=len(lab.events)
        try:
            t=task(a,statement)
            result=lab.solve(t,learn=learn)
        except U.Exhausted:
            result=None
        rows.append(dict(domain=domain,statement=statement,learn=learn,result=result,
                         events=lab.events[e:],paid=m.paid-start,ledger=dict(m.count-old)))
    return dict(rows=rows,paid=m.paid,programs=len(lab.programs),generators=len(lab.generators))


def write(name,x):
    (ROOT/name).write_text(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n')


def summarize(data):
    for name,arms in data.items():
        for mode,run in arms.items():
            rows=run['rows']
            score=[sum(bool(r['result']) for r in rows if r['learn']==flag) for flag in [True,False]]
            print(name,mode,*score,run['paid'],run['programs'],run['generators'],flush=True)


if __name__=='__main__':
    f=freeze()
    write('cp81_freeze.json',f)
    data={}
    for name,train,test in f['panels']:
        data[name]={}
        for mode in MODES:
            d=execute(mode,train,test)
            data[name][mode]=d
            summarize({name:{mode:d}})
        write('cp81_results.json',data)
