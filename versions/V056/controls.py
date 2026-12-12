from audit import *
def paths(words):
    g=[];v=0
    for w in words:
        i=0
        for a in w:
            v+=1;g.append((i,a,v));i=v
    return tuple(g)
def trie(words):
    g=set();ids={():0}
    for w in words:
        for n,a in enumerate(w):
            g.add((ids[w[:n]],a,ids.setdefault(w[:n+1],len(ids))))
    return tuple(sorted(g))
def main():
    q=load('main.json');L=list(map(edges,q['reps']))
    a=((0,0,1),);b=((0,1,1),);aa=a+((0,0,2),)
    assert accepts(a,mat(aa)) and accepts(aa,mat(a))
    assert accepts(a,mat(a)) and not accepts(b,mat(a))
    for dest in it.product(range(2),repeat=4):
        G=mat(tuple((i,k,dest[2*k+i]) for k in range(2) for i in range(2)))
        assert accepts(a,G) and accepts(b,G)
    assert not any(accepts(L[4],mat((x,))) for x in L[4]) and accepts(L[4],mat(L[4]))
    print('equivalent syntax, total actions, nonadditivity passed')
    W=list(it.product(range(2),repeat=3))
    xs=[paths([w]) for w in W];ys=[paths(W[:i]+W[i+1:]) for i in range(8)]
    A=set();B=set()
    for v in range(256):
        G=mat(trie([W[j] for j in bits(v)]))
        x=sum(1<<j for j,P in enumerate(xs) if accepts(P,G))
        y=sum(1<<j for j,P in enumerate(ys) if accepts(P,G))
        assert x==v and y==(255 if v==255 else (255^v if v.bit_count()==7 else 0))
        A.add(x);B.add(y)
    print('different signatures for 8 words',len(A),len(B))
    tree=load('optimal_six.json');M=[mat(edges(g)) for g,y,n in tree]
    out=[]
    for w in it.product(range(2),repeat=5):
        h=paths([w]);r=0;trace=''
        while r>=0:
            y=accepts(h,M[r]);trace+=str(int(y));r=tree[r][1 if y else 2]
        j=-r-1
        g=next(g for g in [L[j],h] if accepts(h,mat(g))!=accepts(L[j],mat(g)))
        out.append(dict(target=''.join('AB'[z] for z in w),trace=trace,leaf=j,witness=g,
                    true_answer=accepts(h,mat(g)),inferred_answer=accepts(L[j],mat(g))))
    print('out-of-grammar',len(out),'wrong, distinct leaf count',len(set(z['leaf'] for z in out)))
    print(out[0],show(L[out[0]['leaf']]))
    save('misspecification.json',out)
    c=q['cases']['pool']['nodes'];groups={}
    for j,P in enumerate(L):
        i=0
        for _ in range(12):
            if i<0:break
            (k,),cost,y,no=c[i]
            i=y if (q['canonical']+q['extra_scores'])[k]>>j&1 else no
        groups.setdefault(i,[]).append(j)
    (j,k),=[s for s in groups.values() if len(s)>1]
    g=next(g for g in [L[j],L[k]] if accepts(L[j],mat(g))!=accepts(L[k],mat(g)))
    print('unresolved pair',j,show(L[j]),k,show(L[k]),'witness',show(g))
    assert all((m>>j&1)==(m>>k&1) for H in q['holdout_scores'].values() for m in H)
if __name__=='__main__':main()
