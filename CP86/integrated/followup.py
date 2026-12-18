"""Frozen transfer study after the primary experiment, with no refitting."""
from pathlib import Path
import random,json
from itertools import product
from experiment import evaluate,ARMS,CAP
from panel import datasets

BASE=Path(__file__).resolve().parent
N=24


def panel():
    rng=random.Random(861991)
    old=sum(datasets(),[])
    seen={tuple(row[-1]) for row in old if row[0]=='sequence'}
    panel=[]
    def add(kind,domain,make):
        used={tuple(y for x,y in r[-1]) for r in old if r[0]==kind}
        count=0
        for _ in range(10000):
            f=make()
            ys=tuple(int(f(*x)) for x in domain)
            if len(set(ys))<2 or ys in used:
                continue
            used.add(ys)
            visible=sorted(rng.sample(range(len(domain)),len(domain)*2//3))
            panel.append((kind,kind+str(count),[domain[i] for i in visible],
                          [ys[i] for i in visible],list(zip(domain,ys))))
            count+=1
            if count==N:
                return
        raise ValueError('insufficient distinct functions')
    def numbers():
        terms=[lambda x,y:x,lambda x,y:y,lambda x,y:1]
        for _ in range(rng.randint(2,5)):
            f,g=rng.choices(terms,k=2)
            op=rng.choice(['+','-','*'])
            terms.append(lambda x,y,f=f,g=g,op=op: f(x,y)+g(x,y) if op=='+' else
                         f(x,y)-g(x,y) if op=='-' else f(x,y)*g(x,y))
        return terms[-1]
    def constraints():
        a,b,c=[rng.randint(-2,2) for _ in range(3)]
        return lambda x,y:a*x+b*y<c
    def logic():
        bank=[lambda *x,i=i:x[i] for i in range(4)]
        for _ in range(rng.randint(2,7)):
            f,g=rng.choices(bank,k=2)
            bank.append(lambda *x,f=f,g=g:1-f(*x)*g(*x))
        return bank[-1]
    def graph():
        # Count edges in a fixed subset of three of the six edge positions,
        # or test whether at least two of those positions are occupied.
        ix=rng.sample(range(6),3)
        predicate=rng.randrange(2)
        return lambda *x:sum(x[i] for i in ix)>=2 if predicate else sum(x[i] for i in ix)
    grid=list(product(range(-3,4),repeat=2))
    add('arithmetic',grid,numbers)
    add('constraint',grid,constraints)
    add('logic',list(product(range(2),repeat=4)),logic)
    add('graph',list(product(range(2),repeat=6)),graph)
    count=0
    for _ in range(10000):
        a,b,c=[rng.randint(-2,2) for _ in range(3)]
        seq=[rng.randint(-3,3) for i in range(2)]
        for i in range(2,41):
            seq.append(a*seq[-1]+b*seq[-2]+c)
        if tuple(seq) in seen or len(set(seq[:12]))<4:
            continue
        seen.add(tuple(seq))
        panel.append(('sequence','orbit'+str(count),[(i,*reversed(seq[i-3:i])) for i in range(3,12)],
                      seq[3:12],seq))
        count+=1
        if count==N:
            return panel
    raise ValueError('insufficient orbits')


if __name__=='__main__':
    original=json.loads((BASE/'records.json').read_text())
    if original["cap"]!=CAP:
        raise ValueError("cap mismatch")
    rows=panel()
    print(json.dumps({arm:evaluate(original['state'],rows,arm)
                      for arm in ARMS},separators=(',',':')))
