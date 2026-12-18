"""Post hoc probes with separate branches. None change the primary state."""
from run import *
from itertools import product
from collections import defaultdict
from psolver import finite

def extend(w):
    a=w.a
    bank=[]
    hist=defaultdict(list)
    for obj in w.journal:
        if obj.op!='result':continue
        job,status,_,_,event=obj.args
        if event.op!='event':continue
        bank.append(event)
        hist[job].append(event)
        if status.atom!='miss':continue
        task=event.args[0]
        s=finite.Session(a,'shared',[task],bare=True)
        for prev in bank:s.remember(prev)
        chain=hist[job].copy()
        counts=[]
        for _ in range(9):
            e=s.step(True,96,history=chain)
            chain.append(e)
            counts.append(len(e.args[1].args))
            if e.args[3] is not a.atom(None) or counts[-1]<96:break
            s.todo.append(task)
        yield dict(id=job.args[0].atom,parent=job.args[1].atom,extra=counts,
                   answer=lab.raw(e.args[3]))

def tables(n):
    for v in product(range(n),repeat=n*n):
        yield tuple(v[i:i+n] for i in range(0,n*n,n))

def main():
    data=(HERE/'state.json').read_bytes()
    log=json.loads((HERE/'original_shared-both.json').read_text())
    assert hashlib.sha256(data).hexdigest()==log['sha256']
    w=Workspace.restore(json.loads(data))
    cases=list(tables(3))
    truth=[int(not commutes(t)) for t in cases]
    rows=[]
    for e in log['events']:
        if 'predicted' not in e:continue
        j=e['id']
        pred=list(w.predict(j,cases))
        errors=[i for i,(x,y) in enumerate(zip(pred,truth)) if x!=y]
        r=dict(id=j,block=e['block'],errors=len(errors),false_positive=sum(truth[i]==0 for i in errors))
        if errors:
            i=errors[0]
            r.update(counterexample=cases[i],target=truth[i],prediction=pred[i])
        rows.append(r)
    result=dict(extended=list(extend(w)),panels=rows,positive=sum(truth),total=len(truth))
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
