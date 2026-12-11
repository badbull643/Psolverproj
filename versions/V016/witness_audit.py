"""Independent increasing-cardinality cover enumeration with safe bounds."""
from itertools import combinations
from pathlib import Path
import json,time,math
P=Path(__file__).parent;rows=json.loads((P/'witness_results.json').read_text());t0=time.perf_counter();checks=0;optimal=0;tested=0
for d in rows:
    n,k,t,r=(d[x] for x in ['n','k','t','r']);A=list(map(set,combinations(range(n),k)));B=list(map(set,combinations(range(n),r)));C=list(map(set,combinations(range(n),t)));cores=list(map(set,d['chosen_cores']));assert all(len(c)==t for c in cores)
    for a in A:
        c=next(c for c in cores if c<=a)
        for b in B:assert (c&b) and c&b<=a&b;checks+=1
    # Enumerate every smaller subset of candidate messages, skipping sizes
    # ruled out by the elementary union bound. For n=6 there are <=20 cores.
    coverage=[sum(1<<i for i,a in enumerate(A) if c<=a) for c in C];full=(1<<len(A))-1
    for size in range(math.ceil(len(A)/math.comb(n-t,k-t)),len(cores)):
        for subset in combinations(coverage,size):
            covered=0
            for x in subset:covered|=x
            tested+=1;assert covered!=full,(n,k,t,size)
    optimal+=1
# Pairwise intersections nonempty, triple empty (no single common witness).
X=[{0,1},{1,2},{0,2}];assert all(a&b for a,b in combinations(X,2)) and not set.intersection(*X)
res={'optimality_checks':optimal,'witness_checks':checks,'smaller_cover_subfamilies_tested':tested,'pairwise_compatibility_counterexample':True,'elapsed_ms':round((time.perf_counter()-t0)*1000,3)};print(json.dumps(res,indent=2));(P/'witness_audit_results.json').write_text(json.dumps(res,indent=2)+'\n')
