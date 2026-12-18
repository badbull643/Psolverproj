"""B predicate induction from operation/subset observations and Boolean verdicts."""
from itertools import combinations,product
from lab import Arena,make,raw

def terms():
    v=('x','y')
    return (*v,*(('F',x,y) for x,y in product(v,repeat=2)))

def grammar():
    ts=terms()
    return [('S',t) for t in ts]+[('=',u,v) for u,v in combinations(ts,2)]

def clauses(atoms):
    for n in range(1,4):
        for idx in combinations(range(len(atoms)),n):
            for signs in product((1,-1),repeat=n):
                yield tuple((i+1)*s for i,s in zip(idx,signs))

QUANT=('AA','AE','EA','EE')
def size(t):
    return 1 if isinstance(t,str) else 1+sum(map(size,t[1:]))

def syntax(h,atoms):
    q,lits=h
    parts=[]
    for k in lits:
        atom=atoms[abs(k)-1]
        parts.append(atom if k>0 else ('not',atom))
    return (q,('or',*parts))

def masks(case,atoms):
    f,s=case
    n=len(f)
    pairs=list(product(range(n),repeat=2))
    def val(t,x,y):
        if t=='x':return x
        if t=='y':return y
        return f[val(t[1],x,y)][val(t[2],x,y)]
    def yes(t,x,y):
        z=val(t[1],x,y)
        return z in s if t[0]=='S' else z==val(t[2],x,y)
    full=(1<<(n*n))-1
    rows=[((1<<n)-1)<<(i*n) for i in range(n)]
    bits={}
    for i,t in enumerate(atoms,1):
        bits[i]=sum(1<<k for k,(x,y) in enumerate(pairs) if yes(t,x,y))
        bits[-i]=full^bits[i]
    return bits,full,rows

def predict(h,obs):
    q,lits=h
    bits,full,rows=obs
    m=0
    for k in lits:
        m|=bits[k]
    if q=='AA': return m==full
    if q=='EE': return m!=0
    if q=='AE': return all(m&r for r in rows)
    if q=='EA': return any(m&r==r for r in rows)
    raise ValueError(q)

def initial(cases,verdicts):
    atoms=grammar()
    observations=[masks(c,atoms) for c in cases]
    fits=[]
    tested=0
    for clause in clauses(atoms):
        for q in QUANT:
            h=q,clause
            tested+=1
            if all(predict(h,o)==y for o,y in zip(observations,verdicts,strict=True)):
                fits.append(h)
    return sorted(fits,key=lambda h:(len(h[1]),size(syntax(h,atoms)))),tested

def distinguish(fits,pool,ask):
    atoms=grammar()
    info=[masks(c,atoms) for c in pool]
    log=[]
    while len(fits)>1:
        best=0
        for i,obs in enumerate(info):
            votes=sum(predict(h,obs) for h in fits)
            score=min(votes,len(fits)-votes)
            if score>best:
                best=score
                selected=i
        if best==0:
            break
        answer=ask(pool[selected])
        before=len(fits)
        fits=[h for h in fits if predict(h,info[selected])==answer]
        log.append([selected,answer,before,len(fits)])
    return fits,log

def evaluate(b,case):
    """Interpret the learned B predicate directly, independently of bit masks."""
    f,s=case
    def value(t,x,y):
        if t.kind=='atom':
            return {'x':x,'y':y}[t.atom]
        parts=[value(c,x,y) for c in t.args]
        if t.op=='F': return f[parts[0]][parts[1]]
        if t.op=='S': return parts[0] in s
        if t.op=='=': return parts[0]==parts[1]
        if t.op=='not':return not parts[0]
        if t.op=='or':return any(parts)
        raise ValueError(t.op)
    outer,inner=({'A':all,'E':any}[q] for q in b.op)
    u=range(len(f))
    return outer(inner(value(b.args[0],x,y) for y in u) for x in u)
