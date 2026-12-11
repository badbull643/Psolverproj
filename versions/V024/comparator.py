import experiment as e,followup as f
from experiment import R,x,y,parse,compose,sign,deg,monotone,scalar_factor,potential_span,product_pivot,try_target
import json,time,statistics as stats
from pathlib import Path

def conventional(T,q,k):
    def ret(law,**kw):return dict(status='proved',law=law,**kw)
    g=None; qt=compose(q,T); domain=None;rp=None
    if k:
        powers=[q,qt,compose(qt,T)]
        for m in (1,2):
            sg=sign(powers[m])
            if sg in (1,-1):domain=sg;rp=dict(steps=m,polynomial=str(powers[m]),sign=sg);break
        z=q
        for _ in range(k):z=compose(z,T)
        g=z-q
        if not g:return ret('identity')
        sg=sign(g)
        if sg in (1,-1):return ret('signed_gap',sign=sg)
        if deg(g)*max(map(deg,T))<=60 and compose(g,T)==g:return ret('invariant_increment',g=str(g))
        r,rem=divmod(qt,q)
        if not rem and deg(r)*max(map(deg,T))<=60 and compose(r,T)==r and (k%2==0 or sign(r) in (0,1)):
            return ret('invariant_ratio',r=str(r))
        for m in (0,1):
            h=scalar_factor(powers[m],powers[m+1]);sg=f.order(h,domain) if h is not None else None
            if h is not None and (deg(h)==0 or sg==1 or (sg==-1 and k%2==0)):
                return ret('scalar_order_on_image',steps=m,h=str(h),sign=sg,range=rp)
        if T[0]==y and q==x and k%3==0:
            F=T[1];M=F.to_dict();d=max(F.degree(x),F.degree(y),1)
            if all(M.get((i,j),0)==M.get((j,i),0) for i in range(d+1) for j in range(d+1)):
                idx=next((i for i in range(1,d+1) if M.get((i,i),0)),None)
                if idx is not None:
                    lam=M[idx,idx];h=sum((M.get((j,idx),0)/lam*x**j for j in range(d+1)),R.zero);c=F.get((0,0),0)-lam*h.get((0,0),0)**2;sg=f.order(h,domain)
                    if F==c+lam*h*h.compose(x,y) and sg in (1,-1):return ret('product_on_range',h=str(h),c=str(c),scale=str(lam),sign=sg,range=rp)
    S=potential_span(T,4);a=try_target(S,R.one,'constant_drift',[],{'degree':4})
    if a:return a
    if k:
        for b,law in [(g,'square_gap'),(g.sqf_part(),'squarefree_gap')]:
            a=try_target(S,b*b,law,[],{'degree':4,'base':str(b)})
            if a:return a
    return dict(status='unresolved')
if __name__=='__main__':
    out=[]
    for c in e.P['cases']:
        T=tuple(map(parse,c['T']));q=parse(c['q']);times=[];r=None
        for rep in range(3):
            t=time.perf_counter();a=conventional(T,q,c['lag']);times.append((time.perf_counter()-t)*1000)
            if r is not None:assert r==a
            r=a
        qk=q
        for _ in range(c['lag']):qk=compose(qk,T)
        preflight=(c['lag']>0 and deg(qk-q)*max(map(deg,T))>60)
        out.append(dict(id=c['id'],result=r,ms=times,increment_preflight_exceeds_cap=bool(preflight)));print(c['id'],r.get('law',r['status']),flush=True)
    print('total',sum(z['result']['status']=='proved' for z in out),sum(stats.median(z['ms']) for z in out))
    Path('comparator_results.json').write_text(json.dumps(out,indent=2)+'\n')
