from concept import *
from verdicts import panels,judge
from pathlib import Path
from random import Random
import json

def insist(ok):
    if not ok:
        raise ValueError('failed check')

def save(name,data):
    path=Path(__file__).with_name(name)
    body=json.dumps(data,sort_keys=True,indent=2)+'\n'
    if path.exists():
        insist(path.read_text()==body)
    else:
        path.write_text(body)

def train():
    seed,pool,_=panels()
    atoms=grammar()
    ys=list(map(judge,seed))
    first,n=initial(seed,ys)
    fits,log=distinguish(first,pool,judge)
    insist(len(fits)>0)
    print('tested',n,'seed survivors',len(first),'queries',log,'remaining',len(fits))
    rows=[(i,case,ans) for i,(case,ans) in enumerate(zip(seed,ys))]
    rows.extend((i+len(seed),pool[i],ans) for i,ans,_,_ in log)
    cases=[case for _,case,_ in rows]
    labels=[ans for _,_,ans in rows]
    ablate={}
    for feature in ['F','S','third literal']:
        def allowed(h):
            term=syntax(h,atoms)
            if feature=='third literal':
                return len(h[1])<3
            def has(t):
                return isinstance(t,tuple) and (t[0]==feature or any(has(x) for x in t[1:]))
            return not has(term)
        ablate[feature]=sum(allowed(h) for h in fits)
    rng=Random(715)
    permuted=labels.copy()
    rng.shuffle(permuted)
    shuffled,_=initial(cases,permuted)
    print('exact fits after removal',ablate,'shuffled',len(shuffled))
    # Cost-matched fixed sample control. No evaluation examples used here.
    counts=[]
    obs=list(map(lambda c:masks(c,atoms),pool))
    for _ in range(200):
        ids=rng.sample(range(len(pool)),len(log))
        answers={i:judge(pool[i]) for i in ids}
        counts.append(sum(all(predict(h,obs[i])==answers[i] for i in ids) for h in first))
    print('random survivor median',sorted(counts)[99:101],'as few as active',sum(x<=len(fits) for x in counts))
    a=Arena()
    winner=make(a,syntax(fits[0],atoms))
    concept=a.call('definition',a.atom('C1'),winner)
    insist(all(evaluate(winner,c)==y for c,y in zip(cases,labels)))
    save('C1.json',a.pack(concept))
    save('induction.json',dict(tested=n,seed=[syntax(h,atoms) for h in first],
            pool_size=len(pool),examples=rows,queries=log,answers=[syntax(h,atoms) for h in fits],
            ablations=ablate,permuted_labels=permuted,permuted_survivors=len(shuffled),random=counts))
    print(raw(winner))
if __name__=='__main__':
    train()
