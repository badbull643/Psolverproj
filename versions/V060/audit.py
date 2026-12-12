"""Independent checks by elimination and concrete transcripts. No planner imports."""
from data import *
import csv
from statistics import mean
def table(fname,rows):
    with open(fname,'w',newline='') as f:
        out=csv.DictWriter(f,fieldnames=list(rows[0]));out.writeheader();out.writerows(rows)
def reduce_eq(B,q,y=0):
    while q and q.bit_length() in B:
        x,t=B[q.bit_length()];q^=x;y^=t
    if q:B[q.bit_length()]=(q,y)
    return q,y
def maskxor(A,t):
    z=0
    for j in bits(t):z^=A[j]
    return z
def compile_tree(H,sites,r):
    def node(V,Q,B,F):
        if len(V)==1:
            i=V[0];s=sites[i]
            assert s['site']==i and len(s['path'])==len(Q) and F
            assert s['verify']==[1<<j for j in bits(H[i]) if 1<<j not in Q]
            return i,s['verify']
        d=len(Q)
        step=sites[V[0]]['path'][d]
        assert all(sites[i]['path'][d]==step for i in V)
        q,t,z=step
        assert 1<=q.bit_count()<=r
        new=bool(reduce_eq(B,q)[0])
        assert new==(t is None)
        if new:assert z is None
        else:assert q^maskxor(Q,z)==maskxor(H,t)
        groups={}
        for i in V:groups.setdefault(0 if new else (t>>i)&1,[]).append(i)
        if len(groups)>1 and not F:
            w=min(maskxor(H,u).bit_count() for u in range(1,(1<<len(H))-1))
            assert (w+r-1)//r<=d+1
        return q,t,z,{b:node(I,Q+[q],dict(B),F or (d+1 if len(groups)>1 else 0)) for b,I in groups.items()}
    B={}
    for h in H:assert reduce_eq(B,h)[0]
    return node(list(range(len(H))),[],B,0)
def route(tree,x,H,flip=-1):
    hist=raw=0;j=0
    while len(tree)==4:
        q,t,z,C=tree
        a=parity(x&q)^(j==flip)
        b=0 if t is None else a^parity(hist&z)
        if b not in C:return 'empty',-1,j+1
        hist|=a<<j;j+=1
        if q.bit_count()==1 and a:raw|=q
        tree=C[b]
    i,extra=tree
    for q in extra:
        if parity(x&q)^(j==flip):raw|=q
        j+=1
    if not parity(raw&H[i]):return 'failed_check',i,j
    return ('wrong_values' if (x^raw)&H[i] else 'valid_witness'),i,j
def measures(H,s):
    i=s['site'];V=(1<<len(H))-1;first=reject=0;Q=[];B={};blind=0
    for h in H:reduce_eq(B,h)
    for j,(q,t,z) in enumerate(s['path'],1):
        Q.append(q)
        if t==None:blind+=1
        else:
            W=V&(t if t>>i&1 else ~t)
            if W!=V:first=first or j
            V=W
    assert V==1<<i
    # Any representative of this coset gives the same first contradiction.
    x=reps[i];allq=Q+s['verify']
    for j,q in enumerate(allq,1):
        if reduce_eq(B,q,parity(x&q))==(0,1):reject=j;break
    assert first and reject
    pool=sum(q.bit_count()==2 for q in Q)
    return dict(first=first,blind=blind,reject=reject,locate=len(Q),extra=len(s['verify']),total=len(allq),pool=pool,touches=len(allq)+pool)
def exhaustive(a):
    H=a['H'];n=a['n'];m=len(H)
    X=[[] for h in H];outside=[]
    for x in range(1<<n):
        y=sum(parity(h&x)<<i for i,h in enumerate(H))
        if y.bit_count()==1:X[y.bit_length()-1].append(x)
        else:outside.append((x,'multi' if y else 'zero'))
    assert all(len(L)==1<<(n-m) for L in X)
    return X,outside
def noisy(tree,x,H,i,L):
    # One fault in either member of each reached pair. Third call is then truthful.
    for k in range(2*L):
        p=tree;hist=raw=j=calls=0
        def ask(q):
            nonlocal calls
            a=parity(x&q);b=a^(calls==k);c=a^(calls+1==k);calls+=2
            if b==c:return b
            calls+=1
            return int(b+c+a>=2)
        while len(p)==4:
            q,t,z,C=p;v=ask(q);p=C[0 if t==None else v^parity(hist&z)]
            hist|=v<<j;j+=1
            if q.bit_count()==1 and v:raw|=q
        u,E=p
        for q in E:
            if ask(q):raw|=q
        assert i==u and calls==2*L+1 and not (x^raw)&H[i]
def run():
    global reps
    start=now();R=[];A=[];S=[];C=[];errors=Counter()
    for a,P in zip(read('inputs.json'),read('policies.json'),strict=True):
        H=a['H'];X,O=exhaustive(a);reps=[L[0] for L in X]
        for arm,D in P.items():
            base=dict(family=a['name'],rep=a['rep'],method=arm)
            sites=D['sites'];r=1 if arm in ('synth1','scan') else 2
            tree=compile_tree(H,sites,r)
            C.append(dict(**base,**{k:D['cost'].get(k,0) for k in ('nodes','plans','span_rows','candidates','second','longest','interrupted')}))
            for i,s in enumerate(sites):
                M=measures(H,s);L=M['total']
                R.append(dict(**base,site=i,assignments=len(X[i]),**M,honest2=2*L,one_fault=2*L+1))
                for x in X[i]:assert route(tree,x,H)==('valid_witness',i,L)
                noisy(tree,reps[i],H,i,L)
                for k in range(L):errors[arm,route(tree,reps[i],H,k)[0]]+=1
            # Outside the promise, same syndrome implies same adjusted branch and raw check parity.
            counts=Counter()
            for x,kind in O:counts[kind,route(tree,x,H)[0]]+=1
            for kind in ['multi','zero']:
                A.append(dict(**base,kind=kind,**{k:counts[kind,k] for k in ('empty','failed_check','valid_witness')}))
            assert not counts['zero','valid_witness']
    table('site.csv',R);table('cost.csv',C);table('stress.csv',A)
    table('fault.csv',[dict(method=m,outcome=b,count=c) for (m,b),c in sorted(errors.items())])
    for f in list(dict.fromkeys(q['family'] for q in R))+['equal_family']:
        for method in P:
            G=[q for q in R if q['method']==method and (f==q['family'] or f=='equal_family')]
            def avg(k):
                return round(mean(q[k] for q in G for _ in range(2 if f=='equal_family' and q['family']=='simplex' else 1)),6)
            fields=list(G[0])[5:]
            S.append(dict(family=f,method=method,**{k:avg(k) for k in fields},max_loc=max(q['locate'] for q in G),max_total=max(q['total'] for q in G)))
        print(f,[(v['method'],v['locate'],v['total']) for v in S if v['family']==f])
    table('summary.csv',S)
    print('assignment checks',sum(q['assignments'] for q in R),'external checks',sum(q[k] for q in A for k in ('empty','failed_check','valid_witness')),'faults per test',sum(errors.values()),'protected',2*sum(errors.values()))
    write('audit_ns.json',now()-start)
if __name__=='__main__':run()
