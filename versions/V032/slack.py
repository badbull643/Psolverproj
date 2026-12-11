import time,json
from sympy import Matrix,Rational,eye,zeros
from collections import Counter
start=time.perf_counter()
results={}
raw=json.load(open('bounds_raw.json'))
counts=Counter()
for k,a,b in json.load(open('bounds.json')):
    A,B=Matrix(a),Matrix(b)
    witness=raw[k]['eliminate'][0]
    if witness['rank']==-1:
        continue
    C=Matrix(witness['C']).applyfunc(Rational)
    assert (C-A).is_positive_semidefinite and (B-C).is_positive_semidefinite
    n=A.rows
    endpoint=n-Matrix.vstack(A,B).rank()
    vectors=C.nullspace()
    assert all((C*v).is_zero_matrix for v in vectors)
    assert len(vectors)==n-witness['rank'] and endpoint<=len(vectors)
    results[k]=[endpoint,[list(map(str,v)) for v in vectors]]
    counts['records']+=1
    counts['gain']+=len(vectors)>endpoint
    counts['new']+=len(vectors)>0 and endpoint==0
json.dump(results,open('slack.json','w'))
print(counts,time.perf_counter()-start)
