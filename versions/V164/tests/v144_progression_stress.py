"""Frozen difficult representation/optimizer diagnostic.
Certify every explicit conflict is minimal; use unchanged generic solver
at longer node ceilings, with exact checked-evidence reuse."""
import sys,time
from acquisition_experiment import *
from psolve import budget_naming as B
def minimal_obligation(c,cert):
    supports=R.decode(cert['candidate_rows'])
    row,sub=A.C.fresh(c.source,'minimal_conflict','proper_subset')
    s=c.source.args[0].args[0];phi=c.source.args[-1]
    at=lambda v:T.substitute_many(phi,{s:v})
    q=T.forall(row,T.wrap(supports),~at(row)&T.forall(sub,T.subsets(row),(T.card(sub)==T.card(row))|at(sub)))
    assert T.fast(q)(c.parameters)
    return R.encode(q)
def compute(f):
    a=f['stress'];old=read(OLD/'larger_transfer.json')
    p=next(z['certificate']['program'] for z in old if z['encoding']==a['encoding'])
    records=[];store=B.CheckedStore()
    for size,budgets in [(a['N'],a['node_budgets']),(a['larger_N'],[a['larger_node_budget']])]:
        c=ctx(dict(encoding=a['encoding'],parameters=dict(N=size)),f)
        t=time.process_time_ns();cert=store.prepare(c,p);proof_ns=time.process_time_ns()-t
        assert A.verify(cert)
        start=time.process_time_ns();q=minimal_obligation(c,cert);minimal_ns=time.process_time_ns()-start
        supports=R.decode(cert['candidate_rows']);original=R.decode(cert['source_rows'])
        assert supports==original
        rr=[]
        for cap in budgets:
            start=time.process_time_ns();result=store.optimize(c,p,node_cap=cap,count_cap=f['count_cap'],restarts=f['restarts'],seed=f['seed']);cpu=time.process_time_ns()-start
            rr.append(dict(cap=cap,result=result,cpu_ns=cpu))
            print('stress',size,'rows',len(supports),'cap',cap,'bound',result['lower'],result['upper'],'expanded',result['search']['expanded'],'cpu',round(cpu/1e9,2),flush=True)
        records.append(dict(N=size,rows=len(supports),certificate=cert,minimal_query=q,proof_cpu_ns=proof_ns,minimal_cpu_ns=minimal_ns,runs=rr))
    return dict(records=records,cache=dict(hits=store.hits,misses=store.misses,verifications=store.verifications,source_visits=store.source_visits))
def strip(z):
    return dict(cache=z['cache'],records=[dict(N=r['N'],rows=r['rows'],certificate=r['certificate'],minimal_query=r['minimal_query'],runs=[dict(cap=x['cap'],result=x['result']) for x in r['runs']]) for r in z['records']])
def main():
    z=compute(frozen())
    if '--replay' in sys.argv:
        assert strip(z)==strip(read(ROOT/'progression_stress.json'));print('exact stress replay passed',flush=True)
    else:save(ROOT/'progression_stress.json',z)
if __name__=='__main__':main()
