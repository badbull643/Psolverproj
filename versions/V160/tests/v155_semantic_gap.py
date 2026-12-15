"""Adverse representational test: a field is accessed but cancels
algebraically, so every exact projected input changes despite identical
inner results. The equivalent simplified expression is a supplied
control, not a learned rewrite. No cap/criterion tuning."""
from v155_experiment import *
def main():
    f=config();r,k=T.var('row'),T.var('k');b=T.param('bound');x=r[1]
    original=T.image(r,T.param('rows'),T.wrap((r[0],T.total(k,T.integers(1,b),(k*k+x-x)%43,k%7!=0))))
    simple=T.image(r,T.param('rows'),T.wrap((r[0],T.total(k,T.integers(1,b),k*k%43,k%7!=0))))
    states=[{'bound':4096,'rows':tuple((1000*n+i,1000*n+i+1,n) for i in range(24))} for n in range(16)]
    out=[]
    for tag,q,mode in (('original',original,'wire'),('original',original,'v155'),('supplied_simplification',simple,'v155')):
        e=None if mode=='wire' else F.Adaptive(**factor(f,4))
        start=time.process_time_ns();values=[R.encode(T.fast(q)(v) if e is None else e.evaluate(q,v)) for v in states]
        z=dict(tag=tag,mode=mode,query=R.encode(q),values=values,cpu_ns=time.process_time_ns()-start)
        if e:
            z['evaluator']=e.report();F.replay(z['evaluator'])
            if tag=='original':
                assert not z['evaluator']['selection']['selected']
                assert not e.active.counts['cross_hits']
        if out:assert z['values']==out[0]['values']
        print(tag,mode,'CPU',round(z['cpu_ns']/1e9,4),'hits',e.active.counts['cross_hits'] if e else '-',flush=True)
        out.append(z)
    save(ROOT/'semantic_gap.json',out)
if __name__=='__main__':main()
