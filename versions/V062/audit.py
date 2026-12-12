from itertools import combinations,product
from fit import *
from engine import divide,parity,ids
from diagonal import certificate
from collections import Counter
import csv,statistics
from directions import degree
def exhaustive():
    count=0;attempts=0
    for n in (1,2,3,4):
        # All hypergraphs up to 3 vertices. At 4 vertices, all size <=3 families
        # and all simple graphs (including the empty family).
        if n<=3:groups=([i+1 for i in ids(b)] for b in range(1<<((1<<n)-1)))
        else:
            B=[i for i in range(1,16) if i.bit_count()==2]
            groups=sorted({a for k in range(4) for a in combinations(range(1,16),k)}|{tuple(B[i] for i in ids(b)) for b in range(64)})
        for A in groups:
            count+=1;S=(1<<n)-1;E=(1<<len(A))-1
            L=[sum(1<<j for j,a in enumerate(A) if a>>i&1) for i in range(n)]
            def brute(m):
                for h in product(range(m),repeat=n):
                    if sum(h)%m and all(sum(h[i] for i in ids(x))%m==0 for x in A):return True
                return False
            hit=[m for m in (2,3,4,5,6,7,8) if brute(m)]
            r,_=certificate(n,A)
            if r:check(n,A,['no',{S:r}])
            assert (hit[0] if hit else None)==(r[1] if r and r[1]<=8 else None)
            for p,d in [(2,1),(2,2),(2,3),(3,1),(5,1)]:
                v=divide(S,L,E,Counter(),p,d);attempts+=1
                if v:check(n,A,['no',{S:v}])
                assert bool(v)==(p**d in hit)
            assert bool(parity(S,L,E,Counter()))==(2 in hit)
            y=any(all(sum(1 for j in ids(b) if A[j]>>i&1)==1 for i in range(n)) for b in range(E+1))
            for arm in arms:
                b,_,_=solve(n,A,arm);check(n,A,b);assert (b[0]=='yes')==y
    print('small systems',count,'fixed prime powers',attempts,'decision checks',count*len(arms))
def locked():
    P=read('proofs.json');A=read('test.json');R=list(csv.DictReader(open('cases.csv')));counts=Counter()
    for j,((n,F),rec,d) in enumerate(zip(A,P,read('delayed.json'),strict=True)):
        assert d[0]==rec['wait'][0];check(n,F,d)
        for mode,p in rec.items():
            r=next(r for r in R if int(r['id'])==j and r['method']==mode)
            assert p[0]==r['answer']
            if p[0]!='cap':
                assert check(n,F,p)==int(r['bill'])
                assert p[0]==d[0]
            counts[p[0]]+=1
    print('held',sorted(counts.items()))
    for k,x in enumerate(read('probes.json')):
        n=len(x['perm']);F=x['sets']
        for h in [x['proof'],x['menu'],read('recovered.json')[k]]:
            if h:check(n,F,['no',{(1<<n)-1:h}])
        if k==11:
            pr,c,_=solve(n,F,'mrv');assert pr[0]=='no';check(n,F,pr)
            # weight of central edges 1,1,-1. Triangle weights at rim are 0,1,0 or 1,0,1.
            edges=[(0,1),(0,4),(0,7)];w=[1,1,-1]
            for i,t in zip([1,4,7],w[:3]):
                edges.extend([(i,i+1),(i,i+2),(i+1,i+2)])
                w.extend([(1-t)//2,(1-t)//2,(1+t)//2])
            assert {sum(1<<x['perm'][i] for i in e) for e in edges}==set(F)
            assert all(sum(v for e,v in zip(edges,w) if i in e)==1 for i in range(n))
    for x in read('higher.json'):check(len(x['perm']),x['sets'],['no',{(1<<len(x['perm']))-1:x['proof']}])
    print('follow-up certificates checked. Signed bridge verified')
def theorem():
    # Compare EVERY possible cyclic weight assignment after subtracting constants.
    for n,p,m in [(2,2,2),(4,2,2),(4,2,4),(3,3,2),(3,3,3),(3,3,4)]:
        total=0
        for data in product(range(m),repeat=(n-1)*(p+1)):
            if not sum(data)%m:continue
            V=[[0]+list(data[i*(n-1):(i+1)*(n-1)]) for i in range(p+1)]
            if all((V[0][x]+sum(V[j+1][(y+j*x)%n] for j in range(p)))%m==0 for x in range(n) for y in range(n)):
                assert all(degree(v,m)==p-1 for v in V);total+=1
        print('normalised obstructions',n,p,m,total)
        assert bool(total)==(m%n==0)
def census():
    R=list(csv.DictReader(open('cases.csv')))
    for a in arms:
        Q=[r for r in R if r['method']==a]
        print(a,'unpenalised',round(statistics.geometric_mean(int(r['search'])+int(r['bill']) for r in Q),2),'spent',sum(int(r['search'])+int(r['bill']) for r in Q))
    for i in ['train','test']:
        d=read(i+'.json');print(i,'items',sum(n for n,A in d),'sets',sum(len(A) for n,A in d),'incidences',sum(m.bit_count() for n,A in d for m in A))
    T=read('trials.json')
    print('actual training',sum(v['c']['search']+v['bill'] for t in T for v in t.values()))
    print('penalised training',sum(v['cost'] for t in T for v in t.values()))
    Q=list(csv.DictReader(open('delayed.csv')))
    print('diagonal',Counter(v['status'] for v in Q),round(statistics.geometric_mean(int(v['total']) for v in Q),2))
    for j in [9,10]:
        c=sum(int(r['work']) for r in csv.DictReader(open('recovery.csv')) if int(r['id'])==j)
        prior=int(list(csv.DictReader(open('probes.csv')))[j]['work']);print('recovery',j,'failed',prior,'extra',c,'combined',prior+c)
if __name__=='__main__':
    t=now();locked();census();theorem();exhaustive();write('audit_ns.json',now()-t)
