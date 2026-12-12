from fit import *
from engine import divide
from collections import Counter
from score import table
from extra import probes
def powers(m):
    for x in range(2,m+1):
        p=next(j for j in range(2,x+1) if x%j==0)
        q=x;d=0
        while not q%p:q//=p;d+=1
        if q==1:yield p,d
def main():
    T={};R=[];traces=[];proofs=[];t0=now()
    for z,((f,n,k,_),rec) in enumerate(zip(probes(),read('probes.json'),strict=True)):
        h=rec['proof'];A=rec['sets'];S=(1<<k)-1;J=(1<<len(A))-1
        if n in (21,27) and f=='torus':
            t=now();L=[sum(1<<j for j,a in enumerate(A) if a>>i&1) for i in range(k)]
            for p,d in powers(32):
                counts=Counter();h=divide(S,L,J,counts,p,d)
                traces.append(dict(id=z,modulus=p**d,work=sum(counts[v] for v in ['init','inspect','entries']),found=int(bool(h))))
                if h:break
            T[n]=now()-t
            assert h
        proofs.append(h)
        if not h:continue
        check(k,A,['no',{S:h}]);m=h[1]
        w=[h[2][i] for i in rec['perm']]
        for j in range(k//n):
            v=w[n*j:n*j+n];a=v[:];coef=[]
            for d in range(4):
                coef.append(a[0])
                a=[(a[(i+1)%n]-a[i])%m for i in range(n)]
                if not any(a):break
            assert not any(a)
            assert all((sum(q*math.comb(i,b) for b,q in enumerate(coef))-y)%m==0 for i,y in enumerate(v))
            R.append(dict(id=z,family=f,n=n,m=m,line=j,degree=d,coeff=str(coef),values=str(v),residue=sum(w)%m))
        print(f,n,m,sum(w)%m,'degrees',[v['degree'] for v in R if v['id']==z])
    write('recovered.json',proofs);table('patterns.csv',R);table('recovery.csv',traces)
    write('recover_ns.json',dict(attempt=T,total=now()-t0))
if __name__=='__main__':main()
