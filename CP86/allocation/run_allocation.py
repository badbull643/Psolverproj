"""Train a B decision rule on exposed cases, then freeze across fresh tasks."""
from pathlib import Path
import json
import random
from engine import Arena, search, program
from bridge import audit, columns, attempt

CP = Path(__file__).resolve().parents[1]


def tasks():
    records = [json.loads(x) for x in (CP/'value/records.jsonl').read_text().splitlines()]
    r = records[0]
    train = r['training']
    exclude = set(train+r['dev']+r['test'])
    for x in map(json.loads,(CP/'pilot/CP87/evidence.jsonl').read_text().splitlines()):
        if x.get('n')==4:
            exclude.update(z[0] for z in x['rows'])
    rng = random.Random(860193)
    new = []
    for _ in range(200000):
        bank = columns(4)
        for _ in range(rng.randint(5,26)):
            bank.append(65535 ^ (rng.choice(bank) & rng.choice(bank)))
        t = bank[-1]
        if t not in exclude and all(any((t>>i ^ t>>(i^(1<<j)))&1 for i in range(16))
                                    for j in range(4)):
            new.append(t)
            exclude.add(t)
        if len(new)==192:
            return train,new
    raise ValueError('incomplete panel')


def fit(train,cap,shared):
    a = Arena()
    fields = ['growth','cursor']
    if not shared:
        fields += ['width','pending','distance']
    options = []
    for f in fields:
        for op in ('max','min'):
            p = program(a,f,op)
            rows = [search(t,cap,shared,p) for t in train]
            options.append(dict(rule=a.pack(p),wins=sum(r[0] is not None for r in rows),
                                cost=sum(r[1] for r in rows),
                                votes=[[sum(len(r[3])>k and r[3][k][0]==j for r in rows)
                                        for j in range(2)] for k in range(8)]))
    winner = max(range(len(options)),key=lambda i:(options[i]['wins'],-options[i]['cost']))
    best = options[winner]
    tape = [int(y>x) if x!=y else k%2 for k,(x,y) in enumerate(best['votes'])]
    return dict(options=options,winner=winner,tape=tape)


def control(t,cap,mode):
    history = []
    for j in ([0,1] if mode=='split' else [int(mode=='priority')]):
        p,c = attempt(4,t,j,cap//2 if mode=='split' else cap)
        history.append([j,c,0,None])
        if p is not None:
            if audit(p,4)!=t:
                raise ValueError('control')
            break
    return [p,sum(x[1] for x in history),0,history,0,False]


def experiment(train,test,cap):
    fits = {tag:fit(train,cap,tag=='shared') for tag in ('separate','shared')}
    outcome = {mode:[control(t,cap,mode) for t in test] for mode in ('fifo','priority','split')}
    for tag,log in fits.items():
        shared = tag=='shared'
        selected = log['options'][log['winner']]['rule']
        p = Arena().unpack(json.loads(json.dumps(selected)))
        for label,kw in [('alternate',{}),('tape',dict(tape=log['tape'])),('live',dict(policy=p))]:
            outcome[tag+'_'+label] = [search(t,cap,shared,**kw) for t in test]
    return dict(cap=cap,train=train,test=test,fits=fits,outcome=outcome)


if __name__=='__main__':
    train,test = tasks()
    for cap in (720,2880):
        print(json.dumps(experiment(train,test,cap),separators=(',',':')),flush=True)
