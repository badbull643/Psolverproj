"""Search for intermediate inputs from partial contradictions. No task-type branch in plan()."""
from mine import *
from math import ceil,log2
def full_cols(R,op):
    seen={sum(b<<j for j,b in enumerate(col)) for col in zip(*R)}
    todo=sorted(seen)
    while todo:
        a=todo.pop()
        for b in sorted(seen):
            if op==8:x=a&b
            elif op==6:x=a^b
            else:raise ValueError
            if x not in seen:seen.add(x);todo.append(x)
    return sorted(seen)
def plan(H,R,op):
    F=full_cols(R,op)
    U=(1<<len(F))-1
    C=[sum(1<<h for h,f in enumerate(F) if f>>x&1) for x in range(len(R))]
    count=Counter()
    def meet(S):
        u=U
        for x,v in S:u&=C[x] if v else U^C[x]
        return u
    def rec(H,used):
        count['states']+=1
        assert not meet(H) and all(meet(H[:i]+H[i+1:]) for i in range(len(H)))
        n=len(H)
        if n<=3:return {'witness':H},0
        options=[];half=n//2
        for I in combinations(range(n),half):
            A=[H[i] for i in I];B=[H[i] for i in range(n) if i not in I]
            a=meet(A);b=meet(B)
            for x,c in enumerate(C):
                if x in used:continue
                count['tested']+=1
                if a&c==a and not b&c:options.append((x,A,B))
                if b&c==b and not a&c:options.append((x,B,A))
        assert options
        x,P,N=min(options);count['options']+=len(options)
        no,d=rec(P+[(x,0)],used|{x})
        yes,e=rec(N+[(x,1)],used|{x})
        return dict(ask=x,no=no,yes=yes),1+max(d,e)
    tree,depth=rec(H,{i for i,a in H})
    assert depth==ceil(log2(len(H)-2))
    # Verify terminal contradictions via projected primitive closure on at most three points.
    def check(node,obs):
        if 'witness' in node:
            W=node['witness'];assert set(W)<=set(obs)
            V=sum(a<<i for i,(x,a) in enumerate(W))
            assert not(close(len(W),(op,),seed(R,[x for x,a in W]))>>V&1)
            return
        for i,key in enumerate(['no','yes']):check(node[key],obs+[(node['ask'],i)])
    check(tree,H)
    return dict(start=H,tree=tree,depth=depth,work=dict(count),rules=len(F))
def run():
    out={}
    for name in ['sets','arithmetic']:
        for n in range(3,10):
            top=(1<<n)-1
            R=[[(j>>i)&1 for i in range(n)] for j in range(1<<n)]
            if name=='sets':
                for row in R:row.append(1)
                H=[(top^(1<<i),1) for i in range(n)]+[(0,0)]
                op=8
            else:
                H=[(1<<i,0) for i in range(n)]+[(top,1)]
                op=6
            rng=Random(58100+n);ix=list(range(len(R)));rng.shuffle(ix)
            old={j:i for i,j in enumerate(ix)}
            result=plan([(old[j],v) for j,v in H],[R[j] for j in ix],op)
            result['permutation']=ix;out[name+str(n)]=result
            print(name,n+1,result['depth'],result['work'])
    save('compress.json',out)
if __name__=='__main__':
    t=now();run();save('compress_ns.json',now()-t)
