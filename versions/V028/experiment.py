import itertools as it
import json
import random
import statistics
import time

def cases():
    randomizer = random.Random(2801)
    domain = list(it.product(range(-4, 5), repeat=2))
    families = {
        'agreement': lambda x,y: x==y,
        'cancellation': lambda x,y: x==-y,
        'order': lambda x,y: x<=y,
        'interval': lambda x,y: x<=y<=-x,
        'congruence': lambda x,y: (x-y)%3==0,
        'disjunction': lambda x,y: x==y or x==-y,
        'overlap': lambda x,y: x==y,
    }
    for name, condition in families.items():
        for repeat in range(12):
            left = {x:randomizer.randrange(-20,21) for x in range(-4,5)}
            right = {y:randomizer.randrange(-20,21) for y in range(-4,5)}
            i,j = randomizer.randrange(2),randomizer.randrange(2)
            def observation(x,y):
                a,b = [x,left[x]],[y,right[y]]
                return (tuple(a[::1-2*i]),tuple(b[::1-2*j]))
            positive = [observation(x,y) for x,y in domain if condition(x,y)]
            negative = [observation(x,y) for x,y in domain if not condition(x,y)]
            if name=='overlap':
                negative.append(positive[repeat%len(positive)])
            yield name+str(repeat),positive,negative

def predicates():
    return list(it.product(range(2),range(2),[1,-1],['eq','le','ge',2,3,5,7]))

def test(atom, observation):
    i,j,sign,op=atom
    a,b=observation
    difference=a[i]-sign*b[j]
    if op=='eq':
        return difference==0
    if op=='le':
        return difference<=0
    if op=='ge':
        return difference>=0
    return difference%op==0

def solve(positive,negative,mode):
    atoms=predicates()
    evaluations=trials=0
    full=(1<<len(negative))-1
    masks={}
    for atom in atoms:
        valid=True
        for point in positive:
            evaluations+=1
            if not test(atom,point):
                valid=False
                if mode=='lazy':
                    break
        if valid or mode!='lazy':
            mask=0
            for i,point in enumerate(negative):
                evaluations+=1
                if not test(atom,point):
                    mask|=1<<i
            if valid and mask:
                masks[atom]=mask
    covered=0
    for mask in masks.values():
        covered|=mask
    if covered!=full:
        index=next(i for i in range(len(negative)) if not (covered>>i)&1)
        return dict(witness=index, evaluations=evaluations,trials=trials)
    result=[]
    remaining=full
    while remaining:
        atom=max(masks,key=lambda a:(masks[a]&remaining).bit_count())
        result.append(atom)
        remaining&=~masks[atom]
    if mode!='greedy':
        for size in range(1,len(result)+1):
            for candidate in it.combinations(masks,size):
                trials+=1
                union=0
                for a in candidate:
                    union|=masks[a]
                if union==full:
                    return dict(proof=candidate,evaluations=evaluations,trials=trials)
    return dict(proof=result,evaluations=evaluations,trials=trials)

def main():
    rows=[]
    for name,positive,negative in cases():
        results={}
        for repeat in range(3):
            modes=['eager','lazy','greedy']
            for mode in modes[repeat:]+modes[:repeat]:
                start=time.perf_counter_ns()
                result=solve(positive,negative,mode)
                elapsed=time.perf_counter_ns()-start
                item=results.setdefault(mode,[result,[]])
                assert item[0]==result
                item[1].append(elapsed)
        rows.append([name,positive,negative,results])
    with open('raw.json','w') as output:
        json.dump(rows,output)
    for mode in ['eager','lazy','greedy']:
        records=[r[3][mode] for r in rows]
        print(mode,sum('proof' in result for result,_ in records),
              sum(result['evaluations'] for result,_ in records),
              sum(result['trials'] for result,_ in records),
              sum(statistics.median(t) for _,t in records)/1e6)

if __name__=='__main__':
    main()
