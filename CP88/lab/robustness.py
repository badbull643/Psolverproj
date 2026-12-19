"""Additional tests selected after the first validation."""
from concept import Arena,make,evaluate
from verdicts import *
from learn_concept import save,insist
from test_concept import load
from collections import Counter

def monoids4():
    # Distinguished identity at 0. Every finite monoid of size 4 has a labelling
    # in this form. Tables are not deduplicated modulo isomorphism.
    for rest in product(range(4),repeat=9):
        f=((0,1,2,3),)+tuple((i+1,)+rest[i*3:i*3+3] for i in range(3))
        if associative(f):
            yield f

def run():
    a=Arena()
    c=a.unpack(load('C1.json')).args[1]
    alt=make(a,load('induction.json')['seed'][0])
    seed,pool,unseen=panels()
    excluded={f for f,s in seed+pool}|set(unseen.values())
    counts=Counter()
    example=None
    for f in monoids4():
        if f in excluded:
            counts['excluded']+=1
            continue
        counts['tables']+=1
        for case in allsets(f):
            y=judge(case)
            pred=evaluate(c,case)
            old=evaluate(alt,case)
            counts['cases']+=1
            counts['positive']+=int(y)
            counts['correct']+=int(y==pred)
            counts['first_correct']+=int(y==old)
            if example is None and y!=old:
                example=dict(table=f,s=case[1],actual=y,first=old,learned=pred)
    print(counts,example)
    insist(counts['correct']==counts['cases'])
    save('extra.json',dict(counts=dict(counts),contrast=example))
if __name__=='__main__':
    run()
