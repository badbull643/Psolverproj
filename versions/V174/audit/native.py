"""Generic existing native projection route and frozen controller comparison."""
import sys,json,time
from pathlib import Path
from psolve.spec import Spec
from psolve import projection as P,reasoning as R,bound_composition as B,recursive_bounds as D,costed_bounds as C
from psolve import proof_obligations as O,conditional_decomposition as X,incremental_conditional as I
from v163_experiment import Runtime
from v168_experiment import names
from v172_experiment import budget
out=Path(sys.argv[2]);z={'admitted':False,'arms':{}}
def save():out.write_text(json.dumps(z,indent=1,default=str,sort_keys=True)+'\n')
def main():
    s=Spec(sys.argv[1])
    if s.outside:z['reason']='outside: '+s.outside;save();return
    if s.term is None or s.kind!='max':z['reason']='not a literal maximum term';save();return
    t=time.monotonic()
    try:
        p=P.projection(P.descriptor(s.term,s.params),600000)
        P.check_projection(p)
    except P.Unsupported as e:z['reason']=str(e);z['projection_seconds']=time.monotonic()-t;save();return
    z['projection_seconds']=time.monotonic()-t;z['projection']=p
    if not p['complete']:z['reason']='incomplete projection';save();return
    g=R.decode(p['ground']);es=B.normalized(len(g),[e['mask'] for e in p['conflicts']]);z.update(admitted=True,vertices=len(g),edges=len(es));save()
    ns=names()
    for a,cls in [('V171',O.Controller),('V172',X.Controller),('V173',I.Controller)]:
        rt=Runtime();c=cls(rt,ns['V166'],ns['V163'],budget(192000),C.Cost(192000))
        t=time.monotonic();cpu=time.process_time()
        try:
            cert=D.drain(c.optimize(g,es,3000));secs=time.monotonic()-t;cpu=time.process_time()-cpu
            t=time.monotonic();v=I.verify_any(len(g),es,cert)
            roots=[cert['conditional'],cert['fallback']] if cert.get('kind')=='conditional_intersection_v1' else [cert]
            ok=True
            for root in roots:
                mask=root['witness']['mask']
                w=frozenset(g[j] for j in range(len(g)) if mask>>j&1)
                ok=ok and s.holds(w,s.params)
            assert ok
            assert 0<=c.paid()<=192000 and not c.reserve
            z['arms'][a]=dict(verified=v,certificate=cert,paid=c.paid(),seconds=secs,cpu=cpu,verify_seconds=time.monotonic()-t,
              literal_witness_checked=ok,stats=c.stats(),incremental=getattr(c,'incremental_trace',None),conditional=getattr(c,'conditional_trace',None),component=getattr(c,'component_trace',None),obligations=getattr(c,'obligation_trace',[]))
        except Exception as e:z['arms'][a]={'error':repr(e)}
        save()
if __name__=='__main__':
    try:main()
    except Exception as e:z['error']=repr(e);save();raise
