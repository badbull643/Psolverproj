from concept import Arena,make,evaluate
from learn_concept import save,insist
from verdicts import *
from collections import Counter
from pathlib import Path
import json

def load(name):
    return json.loads(Path(__file__).with_name(name).read_text())

def evaluate_frozen():
    a=Arena()
    concept=a.unpack(load('C1.json'))
    name,pred=concept.args
    fit=load('induction.json')
    naive=make(a,fit['seed'][0])
    counters=Counter()
    seed,pool,unseen=panels()
    in_scope={f for f,s in seed+pool}
    test={}
    for label,f in unseen.items():
        insist(f not in in_scope and associative(f) and identity(f))
        results=[]
        for case in allsets(f):
            y=judge(case)
            z=evaluate(pred,case)
            results.append([case[1],y,z,evaluate(naive,case)])
        print(label,len(results),sum(y for s,y,z,k in results),sum(y==z for s,y,z,k in results),
              sum(y==k for s,y,z,k in results))
        test[label]=dict(table=f,rows=results)
    # Exhaustively classify every table on three points, including the tables
    # used to ask questions. Mark the entire acquisition pool separately.
    example={}
    for f in small():
        assoc,unit=associative(f),identity(f)
        group=('assoc' if assoc else 'other')+('_identity' if unit else '_without')
        if f in in_scope:
            group+='(pool/seed)'
        for case in allsets(f):
            z=evaluate(pred,case)
            y=judge(case)
            # Reference only after induction. Never imported by learner.
            s=case[1]
            reference=all(f[x][y0] in s for x,y0 in product(s,repeat=2))
            insist(z==reference)
            kind=('TP' if y else 'FP') if z else ('FN' if y else 'TN')
            counters[group+' '+kind]+=1
            if z!=y:
                key=group+' '+kind
                if key not in example:
                    badpair=next(((x,y0,f[x][y0]) for x,y0 in product(s,repeat=2) if f[x][y0] not in s),None)
                    example[key]=dict(f=f,s=s,missing=missing(case),outside=badpair)
    print(sorted(counters.items()))
    print(example)
    # Reuse the serialized B predicate to find least extensions by enumeration.
    # No transitivity judge, membership checker or expansion algorithm in selection.
    reuse=[]
    for f,base in [(cyclic(6),(2,)),(unseen['xor8'],(1,2)),(unseen['permutation3'],(1,2))]:
        satisfying=[s for t,s in allsets(f) if set(base)<=set(s) and evaluate(pred,(t,s))]
        least=[s for s in satisfying if all(set(s)<=set(other) for other in satisfying)]
        insist(len(least)==1)
        reuse.append(dict(table=f,base=base,least=least[0],supersets=len(satisfying)))
    print('reuse',[(r['base'],r['least']) for r in reuse])
    insist(sum(counters.values())==3**9*8)
    save('validation.json',dict(heldout=test,three=dict(counters),failures=example,reuse=reuse))
if __name__=='__main__':
    evaluate_frozen()
