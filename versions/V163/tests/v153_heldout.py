"""Independent held-out actual task workflow: changing population, two
ordinary consumers of a common nontrivial arithmetic region, and a
changing relation/lock-conflict query. No prescribed reusable labels."""
from v153_experiment import *
from psolve import evaluator_population as EP,reference_population as P
def run(mode):
    f=frozen153();limits={**f,'max_objects':128,'max_steps':512}
    start=time.process_time_ns()
    pop=P.runtime(limits,{}) if mode=='wire' else EP.runtime(limits,{},evaluator_mode=mode)
    ids=tuple(pop.submit(Q.descriptor('term',T.param('n')*T.param('n')+1,env={'n':n},locks=(n%7,(n*3+1)%11))) for n in range(36))
    r,k,s,key=map(T.var,('r','k','s','key'));rows=T.param('rows')
    n=r[Q.DESC][Q.ENV][0][1]
    # A finite score over each actual task's source environment. It is
    # shared syntactically by two independent ordinary queries, not a
    # named or special evaluator primitive.
    score=T.total(k,T.integers(1,300+n*7),((k*k+3*n*k+n*n)%31),((k+n)%7)!=0)
    done=T.setof(r,rows,r[Q.STATUS]=='done')
    q1=T.image(r,done,T.wrap((r[Q.ID],score)))
    q2=T.total(r,done,score)
    pending=T.setof(r,rows,r[Q.STATUS]=='pending')
    clash=(r[Q.ID]!=s[Q.ID])&T.exists(key,r[Q.DESC][Q.LOCKS],T.member(key,s[Q.DESC][Q.LOCKS]))
    q3=T.image(r,pending,T.wrap((r[Q.ID],T.count(s,pending,clash))))
    results=[]
    for nround in range(6):
        pop.advance(pop.tick+6,scope=ids)
        rel=pop.project(ids);out=[]
        for query in (q1,q2,q3):
            i=pop.submit(Q.descriptor('term',query,env={'rows':rel}));pop.step(i)
            out.append(pop.records[i].public)
        assert sum(v for _,v in out[0])==out[1]
        # Independently check actual pending claim overlaps, not a
        # precomputed evaluator key or a scheduling mutation.
        pend=[r for r in rel if r[Q.STATUS]=='pending']
        expected=frozenset((r[Q.ID],sum(r[Q.ID]!=s[Q.ID] and bool(r[Q.DESC][Q.LOCKS]&s[Q.DESC][Q.LOCKS]) for s in pend)) for r in pend)
        assert out[2]==expected
        results.append(R.encode(tuple(out)))
    z=dict(mode=mode,results=results,events=pop.events,snapshot=R.encode(pop.snapshot()),work=pop.work,cpu_ns=time.process_time_ns()-start,objects=pop.report())
    print(mode,'events',len(z['events']),'CPU',round(z['cpu_ns']/1e9,3),'evaluation',z['objects'].get('evaluator',{}).get('counts'),flush=True)
    return z
def main():
    out=[run(x) for x in ('wire','shared','coarse','coarse_plan')]
    for z in out[1:]:
        for k in ('results','events','snapshot','work'):assert A.canonical(out[0][k])==A.canonical(z[k]),k
    path=ROOT/'heldout.json'
    if '--replay' in sys.argv:assert A.canonical(strip(out))==A.canonical(strip(read(path)))
    else:save(path,out)
if __name__=='__main__':main()
