"""Planner. Takes raw check masks only. No embedded geometry, target or assignment."""
from data import *
from functools import lru_cache
from fractions import Fraction
arms=['scan','full','site','reject','plan2','synth1','synth2']
def reduce_mask(x,table):
    z=0
    for i in bits(x):z^=table[i]
    return z
def update(R,O,q,d):
    # Substitute the new parity equation for its highest free bit.
    w=reduce_mask(q,R);assert w
    p=1<<(w.bit_length()-1)
    t=reduce_mask(q,O)^(1<<d)
    return (tuple(r^w if r&p else r for r in R),
            tuple(o^t if r&p else o for r,o in zip(R,O)))
def catalogue(H,R,cost):
    s=span([reduce_mask(h,R) for h in H]);cost['span_rows']+=len(s)
    # If two rows project to the same support, the offset can differ.
    # Use the earliest witness consistently, and store the full span for synthesis.
    key={}
    for i,x in enumerate(s):key.setdefault(x,i)
    return s,key
def probes(R):
    B=sorted(set(R)-{0})
    return B+sorted(a|b for a,b in combinations(B,2))
def loss(V,mask):
    k=V.bit_count()
    if mask is None:return k*k
    y=(V&mask).bit_count()
    return y*y+(k-y)**2
def pick(H,R,V,base,arm,cost):
    S,K=catalogue(H,R,cost);k=V.bit_count()
    if arm=='scan':
        x=next(1<<i for h in H for i in bits(h) if R[i])
        return [x],None,K
    if arm.startswith('synth'):
        r=int(arm[-1]);opt=None
        for t,w in enumerate(S):
            a=(V&t).bit_count()
            if not 0<a<k:continue
            assert w!=0
            b=w.bit_count();n=(b+r-1)//r
            key=(-Fraction(a*(k-a),n),b,t)
            if opt is None or key<opt:opt=key
        cost['candidates']+=len(S)
        _,_,t=opt
        B=list(bits(S[t]))
        return [sum(1<<i for i in B[j:j+r]) for j in range(0,len(B),r)],t,K
    choices=probes(R);cost['candidates']+=len(choices)
    def second(R2,V2,K2):
        if V2.bit_count()<2:return V2.bit_count()
        cost['second']+=len(K2)
        return min([V2.bit_count()**2]+[loss(V2,t) for w,t in K2.items() if 0<w.bit_count()<=2])
    def metric(x):
        t=K.get(x);b=loss(V,t)
        if arm=='full':return (2*b if t!=None else k*k,)
        if arm=='site':return (b,)
        if arm=='reject':
            return (-(V&t).bit_count() if base and t!=None else 0,b)
        assert arm=='plan2'
        R2,_=update(R,[0]*len(R),x,0)
        _,K2=catalogue(H,R2,cost)
        if t==None:val=second(R2,V,K2)
        else:val=second(R2,V&t,K2)+second(R2,V&~t,K2)
        return (val,b)
    return [min(choices,key=metric)],None,K
def build(H,n,arm):
    C=Counter();out=[];m=len(H);full=(1<<m)-1;raw=span(H)
    def walk(R,O,V,base,d,trail):
        C['nodes']+=1
        if V.bit_count()==1:
            i=V.bit_length()-1
            seen={q for q,t,z in trail if q.bit_count()==1}
            extra=[1<<j for j in bits(H[i]) if 1<<j not in seen]
            out.append(dict(site=i,path=trail,verify=extra))
            return
        Q,idea,K=pick(H,R,V,base,arm,C)
        C['plans']+=1;C['longest']=max(C['longest'],len(Q))
        for j,x in enumerate(Q):
            assert reduce_mask(x,R)==x and d<n
            if j:_,K=catalogue(H,R,C)
            t=K.get(x)
            z=None if t==None else reduce_mask(raw[t]^x,O)
            trail=trail+[[x,t,z]]
            R,O=update(R,O,x,d);d+=1
            if t==None:continue
            A=V&t;B=V&~t
            if A and B:
                if j+1<len(Q):C['interrupted']+=1
                walk(R,O,A,False,d,trail)
                walk(R,O,B,base,d,trail)
                return
            if A:base=False
        walk(R,O,V,base,d,trail)
    walk(tuple(1<<i for i in range(n)),(0,)*n,full,True,0,[])
    assert len(out)==m
    return dict(sites=sorted(out,key=lambda r:r['site']),cost=dict(C))
def run():
    T=Counter();P=[]
    for a in read('inputs.json'):
        n=a['n'];H=a['H'];out={}
        for arm in arms:
            t=now();out[arm]=build(H,n,arm);T[a['name']+'_'+arm]+=now()-t
        P.append(out)
        if a['rep']==0:print(a['name'],[(r,sum(len(o['path']) for o in v['sites']),sum(len(o['verify']) for o in v['sites'])) for r,v in out.items()],flush=True)
    write('policies.json',P);write('discover_ns.json',T)
if __name__=='__main__':run()
