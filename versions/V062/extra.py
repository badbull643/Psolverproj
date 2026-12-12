from diagonal import certificate
from fit import *
from score import table
from random import Random
from engine import ids,divide
from collections import Counter
def permute(n,E,i):
    r=Random(629000+i);p=list(range(n));r.shuffle(p)
    A=[sum(1<<p[x] for x in row) for row in E];r.shuffle(A)
    return p,A
def probes():
    for n in (8,12,16,32):
        yield 'cyclic',n,3*n,[[i,n+j,2*n+(i+j)%n] for i in range(n) for j in range(n)]
    for n in (5,7,9,11,15,21,27):
        yield 'torus',n,4*n,[[i,n+j,2*n+(i+j)%n,3*n+(i-j)%n] for i in range(n) for j in range(n)]
    yield 'bridge',3,10,[[0,i] for i in [1,4,7]]+[[i+a,i+b] for i in [1,4,7] for a,b in [(0,1),(0,2),(1,2)]]
def main():
    rows=[];P=[];T=[];total=now()
    for idx,(f,n,k,E) in enumerate(probes()):
        perm,A=permute(k,E,idx);U=(1<<k)-1
        t=now();h,s=certificate(k,A);dt=now()-t
        w=check(k,A,['no',{U:h}]) if h else 0
        t=now();L=[sum(1<<j for j,a in enumerate(A) if a>>i&1) for i in range(k)]
        V=(1<<len(A))-1;C=Counter()
        base=divide(U,L,V,C,2,3) or divide(U,L,V,C,3,1)
        if base:check(k,A,['no',{U:base}])
        T.append([dt,now()-t])
        if f=='cyclic':expected=n&-n
        elif f=='torus' and n%3==0:
            expected=3
            while n%(3*expected)==0:expected*=3
        else:expected=0
        rows.append(dict(family=f,n=n,found=h[1] if h else 0,predicted=expected,menu=base[1] if base else 0,status=s['status'],work=s['work'],verify=w,peak=s['peak'],rowops=s['rows'],colops=s['columns']))
        P.append(dict(perm=perm,sets=A,proof=h,menu=base))
        print(list(rows[-1].values()),flush=True)
    table('probes.csv',rows);write('probes.json',P)
    # A restart after a failed extra check charges the incomplete probe and full new run.
    Q=[];B=[];W=[]
    for j,(n,A) in enumerate(read('test.json')):
        t=now();p,c,_=solve(n,A,'mrv',64);cost=c['search'];s={};status='early'
        if p[0]=='cap':
            h,s=certificate(n,A);cost+=s['work'];status=s['status']
            if h:p=['no',{(1<<n)-1:h}]
            else:
                p,c,_=solve(n,A,'mrv',12000-64);cost+=c['search']
        v=check(n,A,p) if p[0]!='cap' else 0
        W.append(now()-t);B.append(p)
        Q.append(dict(id=j,answer=p[0],status=status,m=s.get('modulus',0),peak=s.get('peak',0),work=cost,verify=v,total=max(cost+v,10000000 if p[0]=='cap' else 0)))
    table('delayed.csv',Q);write('delayed.json',B)
    write('extra_ns.json',dict(probes=T,delayed=W,total=now()-total))
if __name__=='__main__':main()
