"""When a generated study fails to transfer, try a different research origin."""
from cp81_direction import (freeze as original, panel, hypotheses, ask, digest, write,
                            O, L, U, task, CAP, Invalid)


def feedback(batch):
    budget=len(batch)*CAP
    m=U.Meter(budget)
    a=O.Arena(m)
    roots=[task(a,s) for _,s in batch]
    ranked=sorted(hypotheses(a,m,roots),key=lambda x:-x[0])
    proposals=iter(ranked)
    pending=list(range(len(batch)))
    rows=[]
    labs=[]
    def trial(t,**meta):
        start=m.paid
        m.cap=min(budget,start+CAP)
        try:
            answer=labs[-1].solve(t)
        except U.Exhausted:
            answer=None
        finally:
            m.cap=budget
        rows.append(dict(**meta,lab=len(labs)-1,paid=m.paid-start,result=answer))
        return answer
    def change_focus():
        for bid,parent,path,node in proposals:
            t=ask(a,m,parent,path)
            if t in roots:
                continue
            labs.append(L.Lab(a,m))
            if trial(t,bid=bid,parent=roots.index(parent),path=path,question=a.pack(t)) and labs[-1].generators:
                return True
        return False
    try:
        if not change_focus():
            labs.append(L.Lab(a,m))
        while pending:
            def score(i):
                p=L.Problem(a,m,roots[i])
                length=sum(1 for _ in L.Q.sites(p.expr))
                m.pay('agenda_rank',length)
                for prog in labs[-1].programs:
                    try:
                        v=L.run(m,prog,labs[-1].inputs(p,p.y))
                        if L.E.integer_literal(v) and p.f(v)==p.y:
                            return 0
                    except Invalid:
                        pass
                return length
            i=min(pending,key=score)
            if trial(roots[i],index=i) or not change_focus():
                pending.remove(i)
    except U.Exhausted:
        pass
    return dict(rows=rows,events=[e for lab in labs for e in lab.events],
                paid=m.paid,ledger=dict(m.count),cap=budget)


def freeze():
    f=original()
    h=digest('cp81_feedback.py')
    f['hashes']['cp81_feedback.py']=h
    f['batches']+=[panel(int(h[:12],16)+i) for i in range(3)]
    f['modes']=['feedback']
    return f


if __name__=='__main__':
    f=freeze()
    write('cp81_feedback_freeze.json',f)
    results=[]
    for batch in f['batches']:
        z=feedback(batch)
        print(z['paid'],sum(bool(r['result']) for r in z['rows'] if 'index' in r),
              sum('question' in r for r in z['rows']),flush=True)
        results.append(dict(feedback=z))
    write('cp81_feedback_results.json',results)
