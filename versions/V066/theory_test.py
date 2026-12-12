from itertools import product
from collections import defaultdict
import json

def act(A,v):
    out=0
    for i,c in enumerate(A):
        if v>>i&1:out^=c
    return out

def theorem():
    spaces={frozenset({0})}
    for i in range(1,8):
        spaces.update([S|{x^i for x in S} for S in spaces])
    assert len(spaces)==16
    maps=list(product(range(8),repeat=3))
    def orbit(A,v):
        V=[v]
        for _ in range(6):V.append(act(A,V[-1]))
        return V
    paths={(A,v):orbit(A,v) for A in maps for v in range(1,8)}
    stats={};groups=0
    for S in spaces:
        bucket=defaultdict(list)
        for A in maps:bucket[tuple(act(A,x) for x in sorted(S))].append(A)
        groups+=len(bucket)
        codim=4-len(S).bit_length()
        for As in bucket.values():
            for v in range(1,8):
                V=paths[As[0],v]
                for t in range(1,7):
                    R=stats.setdefault((t,codim),dict(horizon=t,codim=codim,classes=0,vectors_fixed=0,scalars=0,exception=0))
                    Y={paths[A,v][t] for A in As}
                    escape=next((j for j in range(t) if V[j] not in S),None)
                    assert (len(Y)==1)==(escape is None)
                    R['classes']+=1;R['vectors_fixed']+=len(Y)==1
                    for w in range(1,8):
                        R['scalars']+=1
                        fixed=len({(y&w).bit_count()%2 for y in Y})==1
                        if fixed and escape is not None:
                            assert codim==1 and not (w&V[escape]).bit_count()%2 and t-escape>=2
                            R['exception']+=1
                        if escape is None:assert fixed
    # Independently test the family where every completion gives scalar zero.
    tests=0
    for p in (2,3,5,7,11):
        h=p*(p*p-1)
        for b,c in product(range(p),repeat=2):
            x,y=0,1
            for _ in range(h):x,y=b*y%p,(x+c*y)%p
            assert x==0;tests+=1
    return dict(spaces=len(spaces),maps=len(maps),restrictions=groups,family_tests=tests,rows=[stats[x] for x in sorted(stats)])
if __name__=='__main__':print(json.dumps(theorem(),indent=2))
