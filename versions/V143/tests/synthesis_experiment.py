"""Exposed study of the engine's own action grammar, transfer and return criteria."""
import itertools,json,time
from collections import Counter
from psolve import synthesis as Y, obligations as O, terms as T, reasoning as R
from test_synthesis import derived

def main():
    o=derived();env={'n':4}
    r=Y.synthesize(Y.Goal(o),env)
    assert r.certificate.verify(o,env)
    report=dict(derived=r.to_data(),display_query=T.show(r.query),
                display_rules={k:T.show(v.applicability) for k,v in Y.SCHEMAS.items()},
                requirements=Y.requirements(r,env),
                depth_sweep=[Y.synthesize(Y.Goal(o),env,max_depth=i).to_data() for i in range(6)],
                diagnostics=Y.diagnose(Y.Goal(o,'upper_bound',3),env,16))
    t=Y.ProgramTemplate(r.path,Y.Grammar())
    transfers=[]; replay_seconds=fresh_seconds=0
    for names in itertools.permutations(('S','a','b','c')):
        target=derived(names+('m',))
        for value in (2,4,6):
            e={'m':value}
            start=time.perf_counter()
            c=t.instantiate(Y.Goal(target),e)
            elapsed=time.perf_counter()-start
            assert c and c.limit==value*value and c.verify(target,e)
            replay_seconds+=elapsed
            transfers.append(dict(names=names,parameter=value,bound=c.limit,verified=True,seconds=elapsed))
        start=time.perf_counter()
        f=Y.synthesize(Y.Goal(target),{'m':4})
        fresh_seconds+=time.perf_counter()-start
        assert f.certificate and f.certificate.limit==16
    report['transport']=dict(verified=len(transfers),fresh_synthesis_count=24,template_replay_seconds=replay_seconds,
                             fresh_synthesis_seconds=fresh_seconds,transfers=transfers)
    s,a=map(T.var,('S','a'))
    o2=O.UpperBoundObligation.create('S',T.subsets(T.integers(1,None),2),
          T.forall(a,s,a<=20)&T.forall(a,s,T.named('stronger',a<=7)))
    report['refinement']=Y.refine_bound(o2,{})
    assert report['refinement']['status']=='tight_bound'
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
