"""Reproduce CP83. Exam forecasts cannot update a lineage."""
import json,random,hashlib
from pathlib import Path
from collections import Counter
from psolve.b_language import Academy,O,U,L,Invalid,chain,execute,symbols
from cp83_worlds import TRAIN,EXAM

CAP=18000
OUT=Path('evidence83')


def digest(x):
    return hashlib.sha256(U.canon(x)).hexdigest()


def dump(path,x):
    path.write_bytes(U.canon(x))


def fresh(wire=None):
    m=U.Meter(10**8)
    a=O.Arena(m)
    return Academy.load(a,m,wire) if wire else Academy(a,m)


def rows(fn):
    return tuple(fn(i) for i in range(9))


def evidence(s,p,task,bank):
    # Held-out data are evaluated only after model selection and prediction.
    d,k,f=task
    wire=s.a.pack(p)
    key=digest([k,wire])
    if key not in bank:
        proofs=[]
        try:
            v=execute(s.a,s.m,p,13,proofs)
            ok=all(x==f(i) for i,x in enumerate(v))
            bank[key]=dict(name=k,model=wire,proofs=proofs,values=list(map(str,v)),ok=ok)
        except Invalid:
            bank[key]=dict(name=k,model=wire,ok=False)
    return key,bank[key]['ok']


def exam(wire,mode,bank):
    cap=CAP*(4 if mode in ('scalar','exhaustive','beam','directed4') else 1)
    result=[]
    for task in EXAM:
        s=fresh(wire)
        m=s.m
        start=m.paid
        m.cap=start+cap
        p=None
        status='miss'
        try:
            p=s.solve(rows(task[2]),'directed' if mode=='directed4' else mode,width=10000 if mode=='scalar' else 10)
        except U.Exhausted:
            status='cap'
        cost=m.paid-start
        m.cap=10**8
        key=None
        if p:
            key,ok=evidence(s,p,task,bank)
            status='ok' if ok else 'wrong'
        result.append([task[1],status,cost,key])
    return dict(score=sum(z[1]=='ok' for z in result),cost=sum(z[2] for z in result),
                outcomes=result)


def study(seed,mode,bank,initial):
    tasks=list(TRAIN)
    if seed:
        random.Random(seed).shuffle(tasks)
    wire=initial
    report=[]
    for g in range(1,6):
        s=fresh(wire)
        history=[]
        fitted=[]
        for t in tasks[4*g-4:4*g]:
            p=s.solve(rows(t[2]),mode,learn=True)
            fitted.append(p)
            history.append([t[1],bool(p)])
        if mode=='directed':
            s.investigate()
        s.theorize()
        s.generation=g
        goal=s.objective()[0]
        schemas=s.schemas()
        wire=s.save()
        acquisition=s.m.paid
        dump(OUT/f'{seed}-{mode}-{g}.json',wire)
        for record,p,t in zip(history,fitted,tasks[4*g-4:4*g]):
            if p:
                record.append(evidence(s,p,t,bank)[0])
        row=dict(g=g,history=history,hash=digest(wire),acquisition=acquisition,
                 inquiries=len(s.inquiries),recovered=sum(bool(t.args[-1].op) for t in s.inquiries),
                 rules=len(s.rules),schemas=len(schemas),laws=len(s.laws),
                 objective=[z.atom for z in goal.args])
        if mode in ('full','directed') or g==5:
            row[mode]=exam(wire,mode,bank)
        if mode=='directed':
            row['guided']=exam(wire,'guided',bank)
            if g<5:
                row['directed4']=exam(wire,'directed4',bank)
        if mode=='full' and g==5:
            for control in ('once','fixed'):
                row[control]=exam(wire,control,bank)
        report.append(row)
    print(seed,mode,[(x[mode]['score'],x[mode]['cost']) for x in report if mode in x],flush=True)
    return report


def main():
    OUT.mkdir(exist_ok=True)
    bank={}
    s=fresh()
    initial=s.save()
    dump(OUT/'initial.json',initial)
    result=dict(initial_cost=s.m.paid,cold={},studies={})
    for mode in ('full','scalar','exhaustive','beam','guided','narrow'):
        result['cold'][mode]=exam(initial,mode,bank)
        print(mode,result['cold'][mode]['score'],flush=True)
    for seed in (0,83,183):
        result['studies'][seed]={mode:study(seed,mode,bank,initial)
                                 for mode in ('full','no_schema','directed')}
    dump(OUT/'proofs.json',bank)
    dump(OUT/'report.json',result)


if __name__=='__main__':
    main()
