from distinguish_growth import *
from robustness import monoids4
from verdicts import associative,identity,compose,cyclic,table
from collections import Counter

def left(f):
    return any(tuple(row)==tuple(range(len(f))) for row in f)

def panels4():
    rng=Random(6531)
    for f in monoids4():
        yield 'order4_identity0',f
    for n in (4,5):
        for _ in range(200):
            yield 'uniform'+str(n),table(n,lambda i,j:rng.randrange(n))
        for _ in range(200):
            e=rng.randrange(n)
            yield 'planted_left'+str(n),table(n,lambda i,j:j if i==e else rng.randrange(n))
        for f in [table(n,lambda i,j:i),table(n,lambda i,j:j),table(n,min),table(n,max),cyclic(n)]:
            yield 'structured',f
    yield 'structured',compose(list(permutations(range(3))))
    yield 'structured',compose(list(product(range(2),repeat=2)))

def main():
    a=Arena()
    saved=a.unpack(json.loads(Path(__file__).with_name('candidate_rules.json').read_text()))
    u,v=[row.args[0].args[0].args[1] for row in saved.args]
    c1=load_c1(a)
    # Independent interpretation of the exact two-sided candidate after freeze.
    both=make(a,['E','y',['A','x',['and',['=','x',['F','x','y']],['=','x',['F','y','x']]]]])
    rows=getrows()
    found=[r for r in rows[1] if r[2]==raw(both)]
    insist(len(found)==1)
    print('two-sided',found)
    # Spot-check all generated formulas, including eliminated ones, on sample tables.
    rng=Random(127)
    all3=list(small())
    sample=rng.sample(all3,8)
    fast=packed(sample)
    total=0
    for law,info in generate(a,c1):
        insist(fast(law)==sum(1<<i for i,f in enumerate(sample) if interpret(law,f)))
        total+=1
    print(total,'checked on',len(sample))
    insist(all(interpret(u,f)==associative(f) and interpret(v,f)==left(f) and
               interpret(both,f)==identity(f) for f in all3))
    stats={}
    seen=set()
    for label,f in panels4():
        if f in seen: continue
        seen.add(f)
        ctr=stats.setdefault(label,Counter())
        ctr['tables']+=1
        h,k=interpret(u,f),interpret(v,f)
        insist(h==associative(f) and k==left(f))
        ctr['assoc_tables']+=int(h)
        ctr['left_tables']+=int(k)
        ctr['both_tables']+=int(h and k)
        for case in allsets(f):
            ctr['cases']+=1
            actual=judge(case)
            prediction=evaluate(c1,case)
            ctr['unguarded_errors']+=int(prediction!=actual)
            # When v and not C1, contraposition licenses a negative verdict.
            if (h and prediction) or (k and not prediction):
                ctr['decided']+=1
                ctr['positive' if prediction else 'negative']+=1
                insist(actual==prediction)
    print(stats)
    totals=sum(stats.values(),Counter())
    print(totals)
    save('rule_validation.json',dict(by_panel=stats,totals=totals,two_sided=found))
if __name__=='__main__':
    main()
