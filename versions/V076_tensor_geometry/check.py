from pathlib import Path
from fractions import Fraction
from itertools import product
from collections import Counter
from math import dist,fsum
from time import perf_counter
import json,csv,hashlib
def read(n):return json.loads(Path('data/'+n+'.json').read_text())
def hull(points):
    S=sorted(set(points))
    if len(S)<2:return S
    def side(P):
        L=[]
        for x,y in P:
            while len(L)>=2:
                a,b=L[-2];c,d=L[-1]
                if (c-a)*(y-b)-(d-b)*(x-a)>0:break
                L.pop()
            L.append((x,y))
        return L[:-1]
    return side(S)+side(reversed(S))
def width(H):
    return fsum(dist(a,b) for a,b in zip(H,H[1:]+H[:1]))/2
def mass(A,B):
    D=hull([(x-u,y-v) for x,y in B for u,v in A])
    return width(hull(D+[(0,0)]))-width(D)
def feasible(A,B):
    # Need u dot (b-a)>0 for all pairs. Horizontal component +1 or -1
    # suffices after a small perturbation. All bounds are strict.
    for s in (-1,1):
        l=h=None
        for x,y in A:
            for u,v in B:
                if y==v:
                    if (u-x)*s<=0:break
                else:
                    r=Fraction((x-u)*s,v-y)
                    if v>y:l=r if l is None else max(l,r)
                    else:h=r if h is None else min(h,r)
                    if l is not None and h is not None and l>=h:break
            else:continue
            break
        else:return True
    return False
def weights(A,B,grid,scale):
    transform=lambda z:(scale*z[0],z[1])
    a,b=[hull(list(map(transform,S))) for S in (A,B)]
    base=mass(a,b);assert base>0
    vals=[]
    for z in grid:
        v=transform(z)
        m0=mass(hull(a+[v]),b);m1=mass(a,hull(b+[v]))
        assert abs(m0+m1-base)<1e-10 and min(m0,m1)>=-1e-12
        vals.append(max(0,min(1,m1/base)))
    return vals
def main():
    I,E,T=map(read,['inputs','extension','coefficients'])
    rows=[];times=Counter()
    for k,r in E.items():
        X,m,Y=I[k];A=[tuple(x) for x,w in zip(X,Y) if w==1];B=[tuple(x) for x,w in zip(X,Y) if w==2]
        assert m==2 and len(A)+len(B)==len(X)
        i,j,order,t,n=r['params']
        grid=[x for x in product(range(1,2*n+1),repeat=2) if max(x)>n]
        start=perf_counter();P=weights(A,B,grid,1);times['width']+=perf_counter()-start
        start=perf_counter();Q=weights(A,B,grid,10);times['rescaled']+=perf_counter()-start
        start=perf_counter()
        F=[(feasible(A+[x],B),feasible(A,B+[x])) for x in grid]
        times['exact']+=perf_counter()-start
        q,l,h=T[k+':skip']['plan'];u,v,z,o=r['small']
        def tree(x):
            f,i0,j0=l if x[0]*q[0]+x[1]*q[1]<=q[2] else h
            return i0 if not f or x[f[0][1]]<=f[1] else j0
        def simple(x):return o if u*x[0]+v*x[1]<=z else 1-o
        def truth(x):return order[int((t+2)*x[i]+1>=3*x[j]+(n+1)//2)]
        assert all(truth(x)==tree(x)==simple(x)==w-1 for x,w in zip(X,Y))
        assert [list(x) for x in grid if tree(x)!=truth(x)]==r['tree_errors']
        assert [list(x) for x in grid if simple(x)!=truth(x)]==r['small_errors']
        out=[]
        for x,p,w,f in zip(grid,P,Q,F):
            assert any(f)
            for prob in [p,w]:assert (1-prob>1e-8,prob>1e-8)==f
            forced=int(f[1]) if not all(f) else None
            row=dict(case=k,x=x[0],y=x[1],forced=forced,p1=round(p,12),p1_x10=round(w,12),tree=tree(x),small=simple(x),truth=truth(x))
            out.append(row)
        rows+=out
        print(k,'closest half',*[min(out,key=lambda e:abs(e[col]-.5)) for col in ['p1','p1_x10']])
    with open('predictions.csv','w',newline='') as f:
        w=csv.DictWriter(f,rows[0].keys(),lineterminator='\n');w.writeheader();w.writerows(rows)
    for k in list(E)+['all']:
        L=[z for z in rows if k in ('all',z['case'])]
        def totals(z):
            p=z['p1'];q=z['p1_x10'];y=z['truth'];forced=z['forced']
            return [1,forced!=None,forced!=None and forced!=y,z['tree']!=y,z['tree']!=y and forced!=None,z['small']!=y,(p>.5)!=y,p==.5,(q>.5)!=y,q==.5,(q>.5)!=(p>.5)]
        print(k,list(map(sum,zip(*(totals(z) for z in L)))))
    print('seconds',times)
if __name__=='__main__':main()
