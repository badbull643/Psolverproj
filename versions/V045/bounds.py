from profiles import *
@cache
def choices(g,w,h,v):
    # P until at most two columns, Q immediately force one row loss,
    # S allow free choice at each outside prefix.
    q=drop(g,w,h,v)
    if len(set(h))<=2:
        p=raw(bytes(x>>i&1 for x in h for i in g),w+v)
        return p,p
    R=[(c,choices(g,w,a,u),choices(g,w,b,u)) for c,a,b,u in moves(h,v)]
    p,s=[min(c+max(a[j],b[j]) for c,a,b in R) for j in range(2)]
    return p,min(s,q)
if __name__=='__main__':
 t=time.perf_counter()
 for name in ['sweep5','sweep15','stress']:
    H=Counter();bad=[]
    with open(name+'.checks','w') as out:
        for n,((g,w,h,v,d,z),rec) in enumerate(zip(tasks(name),map(json.loads,open(name+'.metrics')),strict=True)):
            p,s=choices(g,w,h,v)
            r,l,q=rec[3],rec[-3],rec[-2]
            assert n==rec[0] and d<=s<=min(p,q) and p<=3*d-2*r
            assert 3*s<=5*d
            H['pExact']+=p==d;H['bestExact']+=min(p,q)==d;H['sExact']+=s==d
            H['P5']+=100*p<=105*d
            H['best5']+=100*min(p,q)<=105*d
            H['s5']+=100*s<=105*d
            H['lowerCert5']+=100*s<=105*l
            H['Sbetter']+=s<min(p,q)
            H['zeroOrS']+=min(z,s)==d
            H['zeroAndSbad']+=min(z,s)>d
            if min(z,s)>d:bad.append((n,d,z,p,q,s))
            print(json.dumps([n,p,s]),file=out)
            if n%500==499:
                for f in (split,raw,info,two,drop,choices):f.cache_clear()
    print(name,H,bad[:10],time.perf_counter()-t,resource.getrusage(0).ru_maxrss,flush=True)
