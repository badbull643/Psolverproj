import experiment as e
from experiment import R,x,y,PARAM,parse,compose,sign,monotone,deg,Span,potential_span,scalar_factor
import time,json,itertools as it
from pathlib import Path

def order(h,domain):
    sg=monotone(h)
    if sg in (1,-1):return sg
    if not domain:return None
    d=h.diff(x)
    if domain==-1:d=d.compose(x,-x)
    if not d:return None
    for v in (1,-1):
        if all(v*c>0 for c in d.values()):return v
    return None

def repair(T,q,k):
    if not k:return {'status':'unresolved','reason':'no cycle goal'}
    qt=q;powers=[q];range_proof=None;domain=None
    for i in (1,2):
        qt=compose(qt,T);powers.append(qt);sg=sign(qt)
        if sg in (1,-1) and range_proof is None:range_proof={'steps':i,'polynomial':str(qt),'sign':sg};domain=sg
    for m in (0,1):
        h=scalar_factor(powers[m],powers[m+1]);sg=order(h,domain) if h is not None else None
        if h is not None and (deg(h)==0 or sg==1 or (sg==-1 and k%2==0)):
            return dict(status='proved',law='scalar_order_on_image',steps=m,h=str(h),sign=sg,range=range_proof)
    qt=q
    for _ in range(k):qt=compose(qt,T)
    g=qt-q;S=potential_span(T,PARAM['potential_total_degree']);H=Span()
    for j in range(PARAM['anchor_degree']+1):
        r,_=S.reduce(g*q**j);H.add(r,x**j)
    ker=H.kernel;out=dict(status='unresolved',law='ordered_pairing_extended',kernel=[str(h) for h in ker],quotient_rank=len(H.b),range=range_proof)
    for h in ker+[a+sg*b for a,b in it.combinations(ker,2) for sg in (1,-1)]:
        sg=order(h,domain)
        if sg in (1,-1):
            target=g*h.compose(x,q);r,V=S.reduce(target);assert not r
            out.update(status='proved',h=str(h),sign=sg,potential=str(V));return out
    return out
if __name__=='__main__':
    res=json.loads(Path('results.json').read_text());unresolved={a['id'] for a in res if a['results']['discovery']['status']=='unresolved'};out=[]
    for c in e.P['cases']:
        if c['id'] not in unresolved:continue
        T=tuple(map(parse,c['T']));q=parse(c['q']);t=time.perf_counter();r=repair(T,q,c['lag']);out.append(dict(id=c['id'],result=r,ms=(time.perf_counter()-t)*1000));print(c['id'],r,flush=True)
    Path('followup_results.json').write_text(json.dumps(out,indent=2)+'\n')
