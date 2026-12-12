"""Full binary lookahead using 2x2 contingency tables and exact integer weights."""
from prepare import *
from struct import Struct
import sys
arms=[a+str(h) for a in ['short','any','prior','uniform','edge'] for h in [1,2]]+['shortF','priorF']
def context(q):
    n=len(q['D']);F=q['F'];K=[];C=[];m=len(F)
    assert m<2**32
    for g,v in enumerate(q['sizes']):
        k=len(K);K.extend([g]*v)
        C.append([int.from_bytes(bytes(sum(((f>>x)&1)<<j for j,f in enumerate(F[u:min(u+8,k+v)]))
                    for u in range(k,k+v,8)),'little') for x in range(n)])
    pred=[sum(1<<(32*i) for i in bits(f)) for f in F]
    return n,K,C,pred
def flags(L,B,Y,n):
    # Residual forbidden assignments on one or two as yet unqueried inputs.
    one=[0]*n;two=[[0]*n for _ in range(n)]
    for M,V in L:
        if (V^Y)&M&B:continue
        A=M&~B
        if not A:return [3]*n,two
        if A.bit_count()>2:continue
        i=(A&-A).bit_length()-1
        if A==1<<i:one[i]|=1<<((V>>i)&1)
        else:
            j=A.bit_length()-1;two[i][j]|=1<<(2*(V>>i&1)+(V>>j&1))
    return one,two
def add(a,b):return a[0]+b[0],a[1]+b[1]
def diff(a,b):return (a[0]-b[0],a[1]-b[1],a[2]-b[2],a[3]-b[3])
def build(q,ctx,arm):
    F=q['F'];W=q['prior'];n,K,C,pred=ctx
    obj=arm[:-1];horizon=arm[-1];T=[];work=Counter();unpack=Struct('<'+'I'*n).unpack
    def score(a,hit):
        i,j,k,l=a
        if obj in ('uniform','edge'):
            t=i+j+k+l
            if obj=='uniform':return 0,t*t
            return t*(i*(j+k+l)+j*(k+l)+k*l),t*t
        t=i*W[0]+j*W[1]+k*W[2]+l*W[3]
        return (t if (obj=='short' and not hit) or (obj=='any' and i) else 0),t*t
    def choose(H,B,Y):
        U=[i for i in range(n) if not B>>i&1]
        G=[0]*4;off=[0,q['sizes'][0],sum(q['sizes'][:2]),sum(q['sizes'][:3])]
        for h in H:
            g=K[h];G[g]|=1<<(h-off[g])
        A=[v.bit_count() for v in G]
        masks={i:tuple(c[i]&v for c,v in zip(C,G)) for i in U}
        count={i:tuple(w.bit_count() for w in masks[i]) for i in U}
        if obj=='short':one,two=flags(q['rules'],B,Y,n)
        else:one=[0]*n;two=[[0]*n for _ in range(n)]
        single={i:add(score(count[i],one[i]&2),score(diff(A,count[i]),one[i]&1)) for i in U}
        work['planned']+=1;work['singles']+=len(U)
        if horizon=='1':return min(U,key=single.get),None,None
        fixed={i:None for i in U};best={(i,v):None for i in U for v in (0,1)}
        work['pairs']+=len(U)*(len(U)-1)//2
        for i,j in combinations(U,2):
            u=masks[i];v=masks[j]
            d=((u[0]&v[0]).bit_count(),(u[1]&v[1]).bit_count(),(u[2]&v[2]).bit_count(),(u[3]&v[3]).bit_count())
            b=diff(count[j],d);c=diff(count[i],d);a=diff(diff(A,count[i]),b)
            M=two[i][j];p=one[i];r=one[j]
            s0=score(a,(p|r|M)&1);s1=score(b,(p&1)|((r|M)&2))
            s2=score(c,(p&2)|(r&1)|(M&4));s3=score(d,((p|r)&2)|(M&8))
            left=add(s0,s1);right=add(s2,s3);t=add(left,right)
            for x,y,z,o in [(i,j,left,right),(j,i,add(s0,s2),add(s1,s3))]:
                if fixed[x] is None or (t,y)<fixed[x]:fixed[x]=(t,y)
                for answer,value in [(0,z),(1,o)]:
                    slot=x,answer
                    if best[slot] is None or (value,y)<best[slot]:best[slot]=(value,y)
        adaptive=min((add(best[i,0][0],best[i,1][0]),single[i],i,best[i,0][1],best[i,1][1]) for i in U)
        shared=min((fixed[i][0],single[i],i,fixed[i][1],fixed[i][1]) for i in U)
        assert adaptive[0]<=shared[0]
        if adaptive[0][0]<shared[0][0]:work['strict_primary']+=1
        if adaptive[0]<shared[0]:work['strict_lex']+=1
        if adaptive[3]!=adaptive[4]:work['different']+=1
        _,_,i,no,yes=shared if horizon=='F' else adaptive
        return i,no,yes
    def rec(H,B,Y,d,force=None):
        if not H:return None
        if len(H)==1:return -1-H[0]
        ix=len(T);T.append(None);work['visits']+=len(H)
        no=yes=None
        if d>=8:
            z=sum(pred[i] for i in H)
            a=unpack(z.to_bytes(4*n,'little'))
            x=min(range(n),key=lambda i:abs(len(H)-2*a[i]))
            assert 0<a[x]<len(H)
            work['finish_scores']+=n
        elif force is not None:x=force
        else:x,no,yes=choose(H,B,Y)
        assert not B>>x&1
        P=[];N=[]
        for h in H:(P if F[h]>>x&1 else N).append(h)
        u=B|(1<<x);T[ix]=[x,rec(P,u,Y|(1<<x),d+1,yes),rec(N,u,Y,d+1,no)]
        return ix
    assert rec(list(range(len(F))),0,0,0)==0
    assert work['pairs']<=187935
    return dict(tree=T,work=dict(work))
def run(name):
    t=now();q=load(name+'.json');ctx=context(q);T={'context':now()-t}
    for a in arms:
        t=now();R=build(q,ctx,a);T[a]=now()-t
        save(name+'_'+a+'.json',R)
        print(name,a,len(R['tree']),R['work'],flush=True)
    save(name+'_ns.json',T)
if __name__=='__main__':
    for name in domains:run(name)
