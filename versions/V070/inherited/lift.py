"""Additional diagnostic with the desired relation as a separate input."""
from itertools import combinations,product
from syntax import normalize,extend,forward,reduce,coordinates
from build import separate
from collections import Counter
from pathlib import Path
import csv,json,time,hashlib
from lift_data import extra
from verify import word,labels
def bank(cols,n):
    V=[0]
    for w,c in cols:V.extend([x^c for x in V])
    return V
def mask(g,x,y,U):
    return ((~x&~y if g&1 else 0)|(~x&y if g&2 else 0)|(x&~y if g&4 else 0)|(x&y if g&8 else 0))&U
def special(R,P,n):
    if not P:return []
    x,y=P[0];q=R[x]^R[y];h=q&-q
    if not q or any(R[i]^R[j]!=q for i,j in P):return None
    B={}
    for i,j in P:extend(R[x]^R[i],B);extend(R[x]^R[j],B)
    d=max(R).bit_length();out=[]
    for k in range(d):
        if k not in B:
            f=sum(((reduce(1<<t,B)>>k)&1)<<t for t in range(d))
            out.append((h,f,4 if (R[x]&f).bit_count()%2 else 8))
    return out
def route(A,b,L,arm):
    orig,R,fmoves=forward(A,b);d=len(orig);n=len(b);U=(1<<n)-1
    V=bank(orig,n) if arm in ('generic','break','protect') else None
    P=[(i,j) for i,j in combinations(range(n),2) if L[i]==L[j]]
    cols=list(orig);ops=[];fail=[];C=Counter();B={}
    for w,v in cols:extend(v,B)
    def value(i):
        if V is not None:return V[i]
        x=0
        for k in coordinates(i):x^=cols[k][1]
        return x
    def inspect():
        C['checks']+=1
        clash,ans=separate(cols,L,C)
        if clash:fail.append(clash)
        return clash,ans
    def add(i,j,g,v):
        ops.append((i,j,g));cols.append((None,v))
    clash,ans=inspect()
    if clash and arm=='special':
        choices=special(R,P,n)
        if choices is not None:
            for i,j,g in choices:
                C['tried']+=1;v=normalize(mask(g,value(i),value(j),U),n)
                add(i,j,g,v)
            clash,ans=inspect()
    elif clash and arm=='quadratic':
        for x,y in combinations(range(d),2):
            C['tried']+=1;i=1<<x;j=1<<y;v=value(i)&value(j)
            add(i,j,8,v);clash,ans=inspect()
            if not clash:break
    elif clash:
        def options():
            for i,j in combinations(range(1,1<<d),2):
                for g in range(16):yield i,j,g
        while clash:
            changed=False
            for i,j,g in options():
                C['tried']+=1;v=normalize(mask(g,V[i],V[j],U),n)
                if arm=='generic':
                    if not extend(v,B):continue
                else:
                    if (clash[0]&v).bit_count()%2==0:continue
                    if arm=='protect' and any(((v>>s)^(v>>t))&1 for s,t in P):continue
                    assert extend(v,B)
                add(i,j,g,v);clash,ans=inspect();changed=True
                if not clash or arm!='generic':break
            if arm=='generic' or not changed:break
    return dict(words=[w for w,v in orig],gates=ops,answer=ans,failures=fail,cost=dict(C),basis_moves=fmoves)
def validate(A,b,L,r):
    n=len(L);V=range(n)
    bits=[word(A,b,w) for w in r['words']]
    raw=[[((c>>i)&1)^(c&1) for c in bits] for i in V]
    def bit(z,u):return sum(x for j,x in enumerate(z) if u>>j&1)%2
    if r['answer'] is None:
        # A global obstruction must annihilate all monomials, including the linear terms.
        w,i,j=r['failures'][-1]
        T=[v for v in V if (w>>v)&1]
        odd={k for k in set(L) if sum(L[v]==k for v in T)%2}
        if L[i]==L[j] or odd!={L[i],L[j]}:return 'abstain'
        for s,t in product(range(len(bits)),repeat=2):
            if sum(raw[v][s]*raw[v][t] for v in T)%2:return 'abstain'
        return 'impossible'
    Y=[]
    for z in raw:
        h=z+[((g>>(2*bit(z,u)+bit(z,v)))&1)^(g&1) for u,v,g in r['gates']]
        Y.append(tuple(bit(h,u) for u in r['answer']))
    assert labels(Y)==labels(L)
    return 'solved'
def main():
    for f in ['LIFT_PLAN.sha256','LIFT_CODE.sha256']:
        for line in Path(f).read_text().splitlines():
            h,p=line.split('  ');assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h
    start=time.perf_counter_ns();cases=list(extra());t0=time.perf_counter_ns()
    records=[];detail={};times=[]
    for name,A,b,L,d,k in cases:
        detail[name]={}
        for arm in ['generic','break','protect','quadratic','special']:
            t=time.perf_counter_ns();r=route(A,b,L,arm);u=time.perf_counter_ns()
            status=validate(A,b,L,r);v=time.perf_counter_ns()
            times.append([u-t,v-u]);detail[name][arm]=r
            C=Counter(r['cost'])
            records.append(dict(name=name,d=d,r=k,arm=arm,status=status,tried=C['tried'],checks=C['checks'],gates=len(r['gates']),floor=d-k if type(k)==int else '',moves=r['basis_moves']))
    with open('lift.csv','w',newline='') as f:
        wr=csv.DictWriter(f,list(records[0]),lineterminator='\n');wr.writeheader();wr.writerows(records)
    Path('lift.json').write_text(json.dumps(detail,sort_keys=True)+'\n')
    Path('lift_times.json').write_text(json.dumps(dict(per_case=times,setup=t0-start,total=time.perf_counter_ns()-start))+'\n')
    for group in ('old','new','miss'):
        for arm in ('generic','break','protect','quadratic','special'):
            M=[(r,c) for r,c in zip(records,times) if r['arm']==arm and ('miss' if r['r']=='miss' else 'old' if '_' not in r['name'] else 'new')==group]
            print(group,arm,len(M),Counter(r['status'] for r,c in M),*[sum(r[k] for r,c in M) for k in ('tried','checks','gates')],sum(r['gates']==r['floor'] for r,c in M),*[round(sum(c[i] for r,c in M)/1e6,2) for i in (0,1)])
if __name__=='__main__':main()
