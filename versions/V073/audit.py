"""Independent finite reference. No primary search routine is called."""
from itertools import combinations,product
from collections import Counter
from operator import xor
from functools import reduce
from inherited.validate import outcomes,read
import json,time
from model import compile_task
def load(f):
    with open(f+'.json') as file:return json.load(file)
def save(f,d):
    with open(f+'.json','w') as file:print(json.dumps(d,sort_keys=True,separators=(',',':')),file=file)
def dot(x,y):return (x&y).bit_count()%2
def expand(x,p):
    return x+(1<<p)+sum(((x>>i)&(x>>j)&1)<<k for k,(i,j) in enumerate(combinations(range(p),2),p+1))
def independent(rows):
    piv={};ret=[]
    for i,x in rows:
        while x:
            k=x&-x
            if k not in piv:
                piv[k]=x;ret.append(i);break
            x^=piv[k]
    return ret
def check(k,D,R,H,c):
    if len(D)==3:p,n,r=D
    else:
        p=len(D[3]);O=outcomes(D);n=len(O);U=[D[4]]*(1<<p)
        for h in range(1<<D[2]):
            x,w=read(D,h);U[x]&=w
        c['hidden']+=1<<D[2]
        r=[sum(1<<i for i,w in enumerate(O) if z&w==w) for z in U]
    N=1<<p;X=range(N);V=(1<<N)-1
    P=[sum(dot(x,a)<<x for x in X) for a in X]
    A=[sum(1<<x for x in X if r[x]>>i&1) for i in range(n)]
    assert compile_task(D)==(p,V,[P[1<<j] for j in range(p)],A)
    P2=[expand(x,p) for x in X]
    pairs=[(i,j) for i,j in combinations(range(n),2) if A[i]|A[j]==V]
    const=V in A;lin=gate=quad=const
    for i,j in pairs:
        F=A[i]^A[j];Y=V^A[i];aff={v&F for v in P+[V^w for w in P]}
        lin|=Y in aff
        gate|=lin or any((Y^(u&v&F)) in aff for u,v in combinations(P[1:],2))
        rows=[x for x in X if F>>x&1]
        quad|=len(independent((x,P2[x]) for x in rows))==len(independent((x,(P2[x]<<1)+(Y>>x&1)) for x in rows))
    zones=set((a&~u)|(b&u) for a,b,u in product(A,A,P))
    tree=any(all(any(s&z==s for z in zones) for s in (u,V^u)) for u in P)
    assert not gate or (quad and tree)
    if k.startswith('old_'):
        for method in ('basis','batch','first','table'):
            assert (H[k[4:]+':'+method]['plan'] is not None)==tree
    def answer(a):
        def calc(x,t):
            if len(t)==1:return t[0]
            assert 0<t[0]<N
            return calc(x,t[1+dot(t[0],x)])
        if a[0]=='const':return [a[1]]*N
        if a[0]=='tree':return [calc(x,a[1]) for x in X]
        typ,i,j,b,u,v=a
        assert u<N and v<N
        if typ=='gate':assert b<2*N
        return [[i,j][dot(P2[x],b)^(dot(x,u)*dot(x,v))] for x in X]
    for arm in ['linear','direct','guided','filter','raw','pairtree','ce_guided','ce_direct','quad','tree']:
        rec=R[k+':'+arm];ans=rec['answer']
        status='constant' if const else 'linear' if lin else ('two' if tree else 'no') if arm=='tree' else ('quadratic' if quad else 'no') if arm=='quad' else 'nonlinear' if arm!='linear' and gate else 'no'
        assert rec['status']==status and bool(ans)==(status!='no'),(k,arm,status)
        if ans:
            for x,a in enumerate(answer(ans)):
                assert 0<=a<n and r[x]>>a&1
                c['accepted_rows']+=1
        seen=set()
        for h,a in rec.get('log',[]):
            fails=[x for x,b in enumerate(answer(a)) if not (r[x]>>b&1)]
            assert fails[0]==h and not seen.intersection(fails)
            seen.add(h);c['refutations']+=1
        for entry in rec['proof']:
            i,j=entry['pair'];F=A[i]^A[j];Y=V^A[i];t=entry['tag']
            def dep(t):
                assert (t&F)==t and not t.bit_count()%2 and reduce(xor,(x for x in X if t>>x&1),0)==0
                return dot(t,Y)
            assert dep(t);c['witnesses']+=1
            if 'menu' in entry:
                Q=[(a,b) for a,b in combinations(range(p),2) if dot(t,P[1<<a]&P[1<<b])]
                assert entry['example']==(list(Q[0]) if Q else None)
                assert entry['menu']==([g for g in range(16) if g.bit_count()%2] if Q else [])
            if 'all' in entry:
                W=entry['all'];u,v=entry['chosen']
                assert len(independent(enumerate(W)))==len(W)
                assert sum(dep(w)<<l for l,w in enumerate(W))==entry['required']
                assert all(dot(w,P[u]&P[v])==dot(w,Y) for w in W)
                if arm=='guided':
                    assert len(W)==F.bit_count()-len(independent((x,x|N) for x in X if F>>x&1))
        c['records']+=1
    return dict(cover=len(pairs),category='empty' if 0 in r else 'many' if not pairs and not const else 'constant' if const else 'affine' if lin else 'one' if gate else 'higher' if quad else 'beyond',tree=tree)
if __name__=='__main__':
    t=time.perf_counter();R=load('plans');H=load('inherited/depth2');c=Counter()
    out={k:check(k,D,R,H,c) for k,D in load('inputs').items()}
    print(c,time.perf_counter()-t);save('audit',out)
