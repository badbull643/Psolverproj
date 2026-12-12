from study import *
def optimal(masks,k,greedy=False):
    # One state is the bit set of possible hidden classes.
    @lru_cache(None)
    def opt(v):
        s=v.bit_count()
        if s<2:return (0,0)
        choices={min(v&a,v&~a) for a in masks}
        choices.discard(0)
        if greedy:
            choices=[min(choices,key=lambda x:(-x.bit_count()*(s-x.bit_count()),x))]
        costs=[]
        for a in choices:
            l,w=opt(a);r,z=opt(v^a)
            costs.append((s+l+r,1+max(w,z)))
        return min(x for x,y in costs),min(y for x,y in costs)
    return opt((1<<k)-1)
def run():
    start=now();q=load('main.json');L=[tuple(map(tuple,t)) for t in q['reps']]
    n=len(L);r=Random(560401);k=9;out=[]

    for _ in range(48):
        ids=r.sample(range(n),k)
        def project(m):return sum(1<<j for j,i in enumerate(ids) if m>>i&1)
        canonical=q['canonical']
        member={project(canonical[i]) for i in ids}
        full=set(map(project,canonical))
        pool=full|set(map(project,q['extra_scores']))
        # Compute signatures of root unions by iterated splitting.
        unions=[0];possible=set()
        for a in range(1,1<<k):
            i=ids[(a&-a).bit_length()-1];base=unions[a&(a-1)]
            m=0
            if not base:m=canonical[i]
            else:
                vb=base|(1<<n);vi=canonical[i]|(1<<n)
                for j,Q in enumerate(splits):
                    if any((vb>>x&1) and (vi>>y&1) for x,y in Q):m|=1<<j
            unions.append(m);h=project(m)
            assert a&h==a
            possible.add(h)
        possible.add(0)
        assert pool<=possible
        # Direct check of selected unions in each panel.
        for a in [3,21,173,511]:
            G=()
            for j in bits(a):G=glue(G,L[ids[j]])
            A=graph(G)
            assert project(unions[a])==sum(1<<t for t,i in enumerate(ids) if check(L[i],A)!=None)
        out.append(dict(ids=ids,realizable=sorted(possible),member=optimal(member,k),full=optimal(full,k),pool=optimal(pool,k),unrestricted=optimal(possible,k),greedy=optimal(possible,k,True)))
    save('panels.json',out);save('panels_ns.json',now()-start)
    for key in ['member','full','pool','unrestricted','greedy']:
        print(key,Counter(x[key] for x in out),sum(x[key][0] for x in out)/432)
if __name__=='__main__':
    s=language();q=load('main.json');meaning=dict(zip(s,q['index']));meaning[()]=len(q['reps'])
    splits=[[(meaning[a],meaning[b]) for a,b in split_pieces(Q)] for Q in [tuple(map(tuple,t)) for t in q['reps']]]
    run()
