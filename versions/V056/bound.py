from study import *
def pivots(C):
    n=len(C);U=(1<<n)-1
    return [i for i,x in enumerate(C) if x!=U and all(y==x or y==U or not(y>>i&1) for y in C)]
def cover(Q,V):
    cover_sets={x&V for x in Q if x&V}
    maximal=sorted(x for x in cover_sets if not any(y!=x and y&x==x for y in cover_sets))
    by={i:[x for x in maximal if x>>i&1] for i in bits(V)}
    @lru_cache(None)
    def opt(v):
        if not v:return ()
        i=min(bits(v),key=lambda i:len(by[i]))
        return min(((x,)+opt(v&~x) for x in by[i]),key=len)
    ans=opt(V)
    print(len(ans),len(maximal),opt.cache_info(),flush=True)
    return ans
def main():
    q=load('main.json');C=q['canonical'];N=len(C);U=(1<<N)-1
    t=now();M=pivots(C);V=sum(1<<i for i in M)
    assert len(M)==44 and C[4]==U
    assert max((x&V).bit_count() for x in C if x!=U)==1
    assert max(x[0] for x in q['cases']['canonical']['times'])==len(M)
    out={'pivots':M}
    for name,rows in [('five',load('five.json')),('pool',list(zip(C+q['extra_scores'],q['reps']+q['extra'])))]:
        print(name,flush=True)
        c=[x for x,g in rows if x!=U]
        ans=cover(c,V)
        out[name]=ans
    save('bound.json',out);save('bound_ns.json',now()-t)
if __name__=='__main__':main()
