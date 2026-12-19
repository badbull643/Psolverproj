"""Post hoc family prioritising coincident outputs after random search missed."""
from distinguish_growth import *
def candidates(n):
    # Two row types: constant and one mutation of x -> x.
    for k in range(n+1):
        for active in combinations(range(n),k):
            for c in range(n):
                opts=[tuple(j if j!=m else c for j in range(n)) for m in range(n) if m!=c]
                for rows in combinations(opts,k):
                    m=dict(zip(active,rows))
                    yield tuple(m.get(i,(c,)*n) for i in range(n))

def main():
    a=Arena()
    c1=load_c1(a)
    r=getrows()[1]
    u,v=[make(a,x[2]) for x in r[:2]]
    log=[]
    for n in (4,5,6,7):
        tested=0
        for idx,f in enumerate(candidates(n)):
            if interpret(u,f)==interpret(v,f):continue
            tested+=1
            for c in allsets(f):
                if judge(c) and not evaluate(c1,c):
                    print(n,idx+1,tested,c)
                    log.append(dict(n=n,tables=idx+1,queries=tested,case=c))
                    break
            else:continue
            break
        else:
            print(n,idx+1,tested,'miss')
            log.append(dict(n=n,tables=idx+1,queries=tested,case=None))
    save('collision.json',log)
if __name__=='__main__':
    main()
