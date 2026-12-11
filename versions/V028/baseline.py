import itertools as it
import json
import statistics
import time
from experiment import predicates,solve,test

def two_atom_or(source,bad):
    valid=[a for a in predicates() if not any(test(a,x) for x in bad)]
    for a,b in it.combinations(valid,2):
        if all(test(a,x) or test(b,x) for x in source):
            return [a,b]

if __name__=='__main__':
    rows=json.load(open('raw.json'))
    times=[]
    repairs={}
    for name,source,bad,results in rows:
        if name.startswith('disjunction'):
            proof=two_atom_or(source,bad)
            assert proof
            repairs[name]=proof
    json.dump(repairs,open('baseline.json','w'))
    print(len(repairs),'two-atom disjunctions')
    for name,source,bad,results in rows:
        samples=[]
        for _ in range(3):
            start=time.perf_counter_ns()
            # The lazy algorithm's exact search is unchanged as a reference.
            exact=solve(source,bad,'lazy')
            samples.append(time.perf_counter_ns()-start)
            assert 'proof' in exact or 'witness' in exact
        times.append(statistics.median(samples))
    print('Repeated source-first reference ms',sum(times)/1e6)
