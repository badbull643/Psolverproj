import itertools as it
import json
import time
from experiment import test,predicates

def repair(source,bad):
    atoms=predicates()
    def encode(point):
        return sum(int(test(a,point))<<i for i,a in enumerate(atoms))
    positive={encode(x) for x in source}
    negative={encode(x) for x in bad}
    overlap=positive & negative
    if overlap:
        return dict(collision=min(overlap), trials=0)
    clauses=[]
    trials=0
    for target in sorted(negative):
        if any(target&mask==value for mask,value in clauses):
            continue
        for size in range(1,len(atoms)+1):
            for indices in it.combinations(range(len(atoms)),size):
                trials+=1
                mask=sum(1<<i for i in indices)
                value=target&mask
                if all(p&mask!=value for p in positive):
                    clauses.append((mask,value))
                    break
            else:
                continue
            break
    return dict(clauses=clauses,trials=trials)

if __name__=='__main__':
    output=[]
    for name,source,bad,results in json.load(open('raw.json')):
        if 'proof' in results['lazy'][0]:
            continue
        start=time.perf_counter_ns()
        result=repair(source,bad)
        output.append([name,result,time.perf_counter_ns()-start])
    json.dump(output,open('repair.json','w'))
    print(len(output),sum('clauses' in r for _,r,_ in output),
          sum(len(r.get('clauses',[])) for _,r,_ in output),
          sum(r['trials'] for _,r,_ in output),sum(t for _,_,t in output)/1e6)
