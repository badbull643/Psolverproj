from opt import *
def make():
    D=load('bound.json');V=sum(1<<i for i in D['pivots']);U=(1<<899)-1
    rows=load('five.json')
    F={x&V:j for j,(x,g) in enumerate(rows) if x!=U}
    G=sorted(x for x in F if x and not any(y!=x and y&x==x for y in F))
    by={i:sorted([x for x in G if x>>i&1],key=lambda x:-x.bit_count()) for i in bits(V)}
    masks=[x for x,g in rows]
    C=Counter()
    @lru_cache(None)
    def tree(v,h):
        if v.bit_count()==1:return -v.bit_length()
        size=v.bit_count()
        if size>1<<h:return None
        choices={}
        for j,m in enumerate(masks):
            x=v&m
            if x!=0 and x!=v and max(x.bit_count(),size-x.bit_count())<=1<<(h-1):
                choices.setdefault(min(x,v^x),j)
        for x in sorted(choices,key=lambda a:abs(size-2*a.bit_count())):
            j=choices[x];y=tree(masks[j]&v,h-1)
            if y==None:continue
            z=tree(v&~masks[j],h-1)
            if z!=None:return j,y,z
        return None
    def finish(chosen):
        C['tried']+=1
        seq=[];sel=set(chosen);v=U
        while sel:
            j=max(sel,key=lambda j:((v&masks[j]).bit_count(),-j))
            sel.remove(j)
            yes=v&masks[j]
            if yes.bit_count()>1<<(12-len(seq)):return None
            seq.append((j,yes));v^=yes
        if v.bit_count()>1<<(13-len(seq)):return None
        R=tree(v,13-len(seq))
        if R is None:return None
        for h,(j,yes) in enumerate(reversed(seq),start=13-len(seq)):
            y=tree(yes,h)
            if y is None:return None
            R=j,y,R
        return R
    @lru_cache(None)
    def go(v,k,s,chosen):
        if v.bit_count()<=s:return finish(chosen)
        if k==0 or sum(sorted(((q&v).bit_count() for q in G),reverse=True)[:k])+s<v.bit_count():return None
        i=min(bits(v),key=lambda i:len(by[i]))
        for x in by[i]:
            R=go(v&~x,k-1,s,tuple(sorted(chosen+(F[x],))))
            if R is not None:return R
        if s:return go(v^(1<<i),k,s-1,chosen)
    R=go(V,11,3,())
    print(C,go.cache_info())
    if R is not None:
        result=flatten(R,rows)
        L=[tuple(map(tuple,t)) for t in load('main.json')['reps']]
        print(assess(result,L));save('optimal_five.json',result)
if __name__=='__main__':
    t=now();make();save('thirteen_ns.json',now()-t)
