"""Run the inherited scalar synthesis route on exactly the same batch roots."""
from cp81_feedback import freeze, task, O, U, CAP, Invalid, write
from cp81_experiment import L, digest


def baseline(batch):
    m=U.Meter(100000000)
    a=O.Arena(m)
    iv=L.IV.Interventions(a,m)
    rows=[]
    for domain,expr in batch:
        before=m.paid
        old=m.count.copy()
        m.cap=before+CAP
        ans=None
        try:
            t=task(a,expr)
            proof,prog,source,trace=iv.solve(t)
            L.C.replay(a,m,t,proof)
            ans=dict(task=a.pack(t),proof=a.pack(proof),source=source,program=prog)
        except (U.Exhausted,Invalid):
            pass
        rows.append(dict(statement=expr,paid=m.paid-before,ledger=dict(m.count-old),result=ans))
    return rows


if __name__=='__main__':
    f=freeze()
    results=[]
    for b in f['batches']:
        r=baseline(b)
        print(sum(bool(x['result']) for x in r),sum(x['paid'] for x in r),flush=True)
        results.append(r)
    write('cp81_comparison_results.json',dict(results=results,hashes={p:digest(p) for p in
          ['cp81_comparison.py','full_engine/psolve/b_interventions.py']}))
