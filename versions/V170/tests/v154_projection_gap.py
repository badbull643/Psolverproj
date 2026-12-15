"""A fixed representational challenge: whole row changes but read field
does not. The equivalent singleton-binder composition is supplied as
an explicit control, NOT discovered by V154. No evaluator opcode added."""
from v154_experiment import *
def main():
    f=protocol();r,u,k=map(T.var,('row','field','k'));bound=T.param('bound')
    def calc(v):return T.total(k,T.integers(1,bound),(k*k+v*k+3)%61,(k+v)%7!=0)
    original=T.image(r,T.param('rows'),T.wrap((r[0],calc(r[1]))))
    projected=T.image(r,T.param('rows'),T.wrap((r[0],T.total(u,T.wrap((r[1],)),calc(u)))))
    states=[{'bound':4096,'rows':tuple((n*1000+i,(i*13+3)%37,n) for i in range(32))} for n in range(16)]
    out=[]
    for tag,t in (('whole_row',original),('explicit_projection',projected)):
        for mode in ('wire','adaptive'):
            e=None if mode=='wire' else L.Adaptive(**learn_kw(f,4))
            start=time.process_time_ns();values=[R.encode(T.fast(t)(env) if e is None else e.evaluate(t,env)) for env in states]
            z=dict(tag=tag,mode=mode,query=R.encode(t),values=values,cpu_ns=time.process_time_ns()-start)
            if e is not None:
                z['evaluator']=e.report();d=z['evaluator']['selection'];replay_decision(d)
                if tag=='whole_row':assert d['selected']==[]
                else:
                    assert any(n[2]==('field',) for n in R.decode(d['names']))
                    assert e.active.counts['cross_hits']>0
            if out:assert z['values']==out[0]['values']
            out.append(z)
            print(tag,mode,'CPU',round(z['cpu_ns']/1e9,4),'names',len(z['evaluator']['selection']['selected']) if e else '-', 'hits',e.active.counts['cross_hits'] if e else '-',flush=True)
    save(ROOT/'projection_gap.json',out)
if __name__=='__main__':main()
