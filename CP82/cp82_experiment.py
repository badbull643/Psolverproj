"""CP82. Each generation restores its entire lineage in a fresh B arena."""
from pathlib import Path
import json
import hashlib
from collections import Counter
from psolve.b_generations import O,U,C,L,Lineage,Invalid,certify
from cp82_worlds import generate,MODES

ROOT=Path(__file__).resolve().parent
CAP=130000


def write(name,x):
    (ROOT/name).write_text(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n')


def load(name):
    return json.loads((ROOT/name).read_text())


def attempt(s,obs,learn=True):
    m,a=s.m,s.a
    record=dict(status='bounded')
    start=m.paid
    before=m.count.copy()
    old=m.cap
    m.cap=min(old,start+CAP)
    try:
        answer=s.conjecture(obs['train'])
        if answer:
            p,rule,parent,value,rejections=answer
            evidence=[certify(a,m,p,row) for row in obs['train']]
            record=dict(status='fit',program=a.pack(p),proofs=evidence,rejections=rejections,
                        edit=[a.pack(x) for x in (rule,parent,value)] if rule else None)
            if learn:
                s.learn(p,rule)
    except U.Exhausted:
        pass
    finally:
        m.cap=old
    record.update(name=obs['name'],paid=m.paid-start,ledger=dict(m.count-before))
    return record


def forecast(s,record,obs):
    # Blind forecasts are recorded separately. No feedback reaches the lineage.
    if not record.get('program'):
        return []
    a,m=s.a,s.m
    p=a.unpack(record['program'])
    out=[]
    for row in obs['test']:
        try:
            value=L.run(m,p,row[:-1])
        except (IndexError,Invalid):
            value=None
        out.append(dict(value=str(value),proof=certify(a,m,p,row) if value==row[-1] else None))
    return out


def freeze():
    files=['cp82_experiment.py','cp82_worlds.py','full_engine/psolve/b_generations.py',
           'full_engine/psolve/b_laboratory.py','full_engine/psolve/scoped_proof.py']
    hashes={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in files}
    seed=int(hashes['cp82_worlds.py'][:12],16)
    return dict(hashes=hashes,cap=CAP,arms=MODES,panels=[generate(seed),generate(seed+1,True)])


def cycle(panel,mode):
    state=None
    logs=[]
    for n,wave in enumerate(panel['waves']+[panel['refs']]):
        m=U.Meter(100000000)
        a=O.Arena(m)
        if state is None:
            s=Lineage(a,m,mode)
        else:
            s=Lineage.restore(a,m,state)
        external=n==len(panel['waves'])
        s.generation=n
        rows=[]
        for obs in wave:
            if external:
                # Every reference family starts with an identical library.
                s=Lineage.restore(a,m,state)
            r=attempt(s,obs,not external)
            r['predictions']=forecast(s,r,obs)
            rows.append(r)
        if not external:
            state=s.snapshot()
        logs.append(dict(rows=rows,state=state if not external else None,
                         paid=m.paid,ledger=dict(m.count)))
    return logs


def solved(r):
    return bool(r['predictions']) and all(v['proof'] for v in r['predictions'])


def summary(data):
    for mode,logs in data.items():
        print(mode,[sum(solved(r) for r in wave['rows']) for wave in logs],
              sum(w['paid'] for w in logs),
              [sum(bool(r.get('edit')) for r in w['rows']) for w in logs],flush=True)


if __name__=='__main__':
    f=freeze()
    write('cp82_freeze.json',f)
    data=[]
    for panel in f['panels']:
        d={}
        for mode in f['arms']:
            d[mode]=cycle(panel,mode)
            summary({mode:d[mode]})
        data.append(d)
    write('cp82_results.json',data)
