"""Run from CP87. Deterministic, disjoint training and evaluation panels."""
import json,random,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'CP86'))
from core import search,bind,size,columns
CAP=180
# Supplied equality priority, using the same tree representation.
equal=((0,1),((0,0),(1,1)))

def scrambled(t,r):
    if isinstance(t,int): return r.randrange(3)
    return tuple(scrambled(a,r) for a in t)

def proposals(p,lib,r):
    pool=[0,1,2,(0,1),*lib]
    if p is not None: pool.append(p)
    out=[p]
    for _ in range(96):
        if len(out)>=12: break
        op=r.choice(pool)
        t=bind(op,*r.choices(pool,k=3))
        if size(t)<=12 and t not in out:
            out.append(t)
            pool.append(t)
    return out

def panel(n,targets,p,lib,seed):
    rows=[]
    for goal in targets:
        t,w=search(n,goal,p,lib,CAP,seed+goal)
        rows.append([goal,t,w])
    return dict(wins=sum(t is not None for _,t,w in rows),
                cost=sum(w for _,t,w in rows),rows=rows)

def lineage(seed,train,tests):
    rng=random.Random(seed)
    lib=[]
    p=None
    for gen in range(1,4):
        tasks=train[16*(gen-1):16*gen]
        key=seed*1000+gen
        trials=[]
        for q in proposals(p,lib,rng):
            # Select priorities with no library so they must work on their own.
            trials.append(dict(p=q,**panel(3,tasks,q,[],key)))
        chosen=max(trials,key=lambda u:(u['wins'],-u['cost']))
        p=chosen['p']
        for goal,t,w in chosen['rows']:
            if t is not None and 0<size(t)<=12 and t not in lib:
                lib.append(t)
        ctrl=random.Random(key)
        arms={'cold':(None,[]),'knowledge':(None,lib),'method':(p,[]),
              'both':(p,lib),'random':(scrambled(p,ctrl) if p is not None else None,[]),
              'equality':(equal,[])}
        for n,goals in tests.items():
            for label,(rule,bank) in arms.items():
                yield dict(seed=seed,gen=gen,n=n,arm=label,policy=rule,
                    library=bank,**panel(n,goals,rule,bank,seed*1000))
        yield dict(seed=seed,gen=gen,arm='training',trials=trials,chosen=p,library=lib)

def main():
    r=random.Random(86087)
    tasks=[i for i in range(256) if i not in columns(3)]
    r.shuffle(tasks)
    tests={3:tasks[48:112],4:r.sample([i for i in range(65536) if i not in columns(4)],64)}
    for seed in (0,85,185,285,385):
        for row in lineage(seed,tasks[:48],tests):
            print(json.dumps(row,separators=(',',':')),flush=True)
if __name__=='__main__': main()
