from opt import *
def upper():
    q=load('main.json');L=[tuple(map(tuple,t)) for t in q['reps']]
    D=load('bound.json');V=sum(1<<i for i in D['pivots']);W=D['five']
    f=load('five.json');U=(1<<899)-1;Z=[(x,j) for j,(x,g) in enumerate(f)]
    ids=[j for x,j in Z if x&V in W]
    def split(v):
        if v.bit_count()==1:return -v.bit_length()
        a,j=min((abs((v&m).bit_count()*2-v.bit_count()),i) for m,i in Z)
        return j,split(v&Z[j][0]),split(v&~Z[j][0])
    def path(v):
        if v.bit_count()==1:return -v.bit_length()
        j=max(ids,key=lambda j:(v&Z[j][0]).bit_count())
        return j,split(v&Z[j][0]),path(v&~Z[j][0])
    tree=flatten(path(U),f);score=assess(tree,L)
    print('5-edge upper',score,flush=True);save('upper5.json',tree)
def lower():
    # Cover all but three distinguished rivals. Prove minimum with bounded DFS.
    q=load('main.json');D=load('bound.json');V=sum(1<<i for i in D['pivots']);U=(1<<len(q['reps']))-1
    F={x&V for x,g in load('five.json') if x!=U}
    G=sorted(x for x in F if x and not any(y!=x and y&x==x for y in F))
    # At most 11 sets may be used before two remaining bits. Filter by total possible gain.
    by={i:sorted([x for x in G if x>>i&1],key=lambda x:-x.bit_count()) for i in bits(V)}
    @lru_cache(None)
    def possible(v,k,skip):
        if v.bit_count()<=skip:return ()
        if k==0 or sum(sorted(((q&v).bit_count() for q in G),reverse=True)[:k])+skip<v.bit_count():return None
        i=min(bits(v),key=lambda i:len(by[i]))
        for x in by[i]:
            r=possible(v&~x,k-1,skip)
            if r is not None:return (x,)+r
        if skip>0:return possible(v^(1<<i),k,skip-1)
        return None
    print('11 to leave <=3',possible(V,11,3) is not None,possible.cache_info())
if __name__=='__main__':
    t=now();upper();p=now();lower();save('capfive_ns.json',[p-t,now()-p])
