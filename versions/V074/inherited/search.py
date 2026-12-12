from itertools import combinations
from model import ones
from collections import Counter
def parities(C):
    P=[0]
    for x in C:P.extend([b^x for b in P])
    return P
def add(B,x,t):
    while x:
        i=x.bit_length()-1
        if i not in B:B[i]=(x,t);return
        y,w=B[i];x^=y;t^=w
def fit(B,y):
    q=0
    while y:
        i=y.bit_length()-1
        if i not in B:return None
        x,t=B[i];q^=t;y^=x
    return q
def dependencies(F,Y,p):
    piv={};W=[];rhs=0
    for i in ones(F):
        x=i|(1<<p);tag=1<<i
        while x:
            j=x.bit_length()-1
            if j not in piv:piv[j]=(x,tag);break
            a,t=piv[j];x^=a;tag^=t
        else:
            if (Y&tag).bit_count()&1:rhs|=1<<len(W)
            W.append(tag)
    return W,rhs
def truth_menu(W,C,P):
    # Test all 16 tables on one interaction seen by the witness.
    I=next(((i,j) for i,j in combinations(range(len(C)),2) if (C[i]&C[j]&W).bit_count()&1),None)
    if I is None:return [],None
    i,j=I
    H=[0]*4
    for x in ones(W):H[2*(x>>i&1)+(x>>j&1)]^=1
    menu=[g for g in range(16) if sum((g>>k&1)*v for k,v in enumerate(H))%2]
    return menu,I
def tree(P,V,A,Cnt):
    # V can be the current sample only.
    def constant(S):return next((i for i,o in enumerate(A) if not S&~o),None)
    def single(S):
        i=constant(S)
        if i is not None:return [i]
        for a in range(1,len(P)):
            Cnt['tree_tests']+=1
            x=constant(S&~P[a])
            if x is not None:
                y=constant(S&P[a])
                if y is not None:return [a,[x],[y]]
    for a in range(1,len(P)):
        Cnt['roots']+=1
        L=single(V&~P[a])
        if L:
            R=single(V&P[a])
            if R:return [a,L,R]
def polynomial(p,i,j,c,u=0,v=0,kind='gate'):
    return [kind,i,j,c,u,v]
def solve(M,arm,mask=None):
    p,V,C,A=M
    if mask is not None:V=mask
    K=Counter();tr=[];live=[]
    def done(code,obj=None):return dict(status=code,answer=obj,proof=tr,cost=dict(K))
    for i,t in enumerate(A):
        if not V&~t:return done('constant',['const',i])
    for i,j in combinations(range(len(A)),2):
        bad=V&~(A[i]|A[j])
        if bad:
            K['overlap']+=1;continue
        F=V&(A[i]^A[j]);Y=V&~A[i];B={}
        for a,w in enumerate(C+[V]):add(B,w&F,1<<a)
        q=fit(B,Y)
        if q is not None:return done('linear',polynomial(p,i,j,q))
        live.append((i,j,F,Y,B))
    if arm=='linear':return done('no')
    if arm=='tree':
        t=tree(parities(C),V,A,K)
        return done('two',['tree',t]) if t else done('no')
    if not live:return done('no')
    P=parities(C) if arm!='quad' else None
    for i,j,F,Y,B in live:
        K['pairs']+=1
        if arm=='quad':
            D=B.copy()
            for a,(s,t) in enumerate(combinations(range(p),2),p+1):
                add(D,F&C[s]&C[t],1<<a);K['columns']+=1
            q=fit(D,Y)
            if q is not None:return done('quadratic',polynomial(p,i,j,q,kind='quad'))
        elif arm=='pairtree':
            t=tree(P,F,[A[i],A[j]],K)
            if t:
                def lab(b):return [i if b[0]==0 else j] if len(b)==1 else [b[0],lab(b[1]),lab(b[2])]
                return done('nonlinear',['tree',lab(t)])
        elif arm=='direct':
            # Choose one argument and solve for the other with the affine correction.
            for a in range(1,len(P)):
                D=B.copy();K['left']+=1
                for k,t in enumerate(C,p+1):add(D,t&P[a]&F,1<<k);K['columns']+=1
                q=fit(D,Y)
                if q is not None:return done('nonlinear',polynomial(p,i,j,q&((2<<p)-1),a,q>>(p+1)))
        else:
            if arm in ('guided','filter'):
                W,rhs=dependencies(F,Y,p)
                assert rhs
                tag=W[(rhs&-rhs).bit_length()-1]
                entry=dict(pair=[i,j],tag=tag);tr.append(entry)
                K['relations']+=len(W)
            if arm in ('raw','filter'):
                for a,b in combinations(range(1,len(P)),2):
                    K['tried']+=1;g=P[a]&P[b]
                    if arm=='filter' and not ((tag&g).bit_count()&1):continue
                    K['corrections']+=1;q=fit(B,Y^(F&g))
                    if q is not None:return done('nonlinear',polynomial(p,i,j,q,a,b))
            elif arm=='guided':
                menu,I=truth_menu(tag,C,P);entry.update(menu=menu,example=I)
                if I is None:continue
                # Contributions of the two-input tables modulo the affine terms.
                assert menu==[1,2,4,7,8,11,13,14]
                for a in range(1,len(P)):
                    K['left']+=1
                    # Each witness t gives a linear equation on b for this a.
                    # Eliminate incrementally, keeping both zero and one obligations.
                    D={};reject=False
                    for idx,t in enumerate(W):
                        L=t&P[a];r=rhs>>idx&1
                        x=sum(((L&c).bit_count()&1)<<j0 for j0,c in enumerate(C))
                        K['checked_relations']+=1
                        while x:
                            j0=x.bit_length()-1
                            if j0 not in D:D[j0]=(x,r);break
                            u,v=D[j0];x^=u;r^=v
                        else:
                            if r:reject=True;break
                    if reject:continue
                    b=0
                    for k in sorted(D):
                        x,r=D[k]
                        if (b&x).bit_count()%2!=r:b|=1<<k
                    q=fit(B,Y^(F&P[a]&P[b]));assert q is not None
                    entry['chosen']=[a,b];entry['required']=rhs;entry['all']=W
                    return done('nonlinear',polynomial(p,i,j,q,a,b))
            else:raise ValueError(arm)
    return done('no')
def value(ans,x,p):
    if ans[0]=='const':return ans[1]
    if ans[0]=='tree':
        r=ans[1]
        while len(r)>1:r=r[1+((r[0]&x).bit_count()%2)]
        return r[0]
    typ,i,j,c,u,v=ans
    bit=((x|(1<<p))&c).bit_count()&1
    if typ=='quad':
        for k,(s,t) in enumerate(combinations(range(p),2),p+1):bit^=(c>>k)&(x>>s)&(x>>t)&1
    else:bit^=(x&u).bit_count()&(x&v).bit_count()&1
    return [i,j][bit]
def cek(M,mode):
    p,V,C,A=M;mask=0;log=[];cnt=Counter();evidence=[]
    for _ in range((1<<p)+1):
        r=solve(M,mode,mask)
        cnt.update(r['cost']);evidence+=r['proof']
        if not r['answer']:break
        for x in range(1<<p):
            cnt['examples_scanned']+=1
            if not A[value(r['answer'],x,p)]>>x&1:
                assert not mask>>x&1;log.append([x,r['answer']]);mask|=1<<x;break
        else:break
    else:raise AssertionError
    r.update(cost=dict(cnt),log=log,proof=evidence);return r
