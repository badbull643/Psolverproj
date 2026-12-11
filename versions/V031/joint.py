import json,itertools,time
from collections import Counter
from sympy import Matrix, symbols, solve, expand, simplify
t=symbols('t', real=True)
def conditions(A,B):
    D=B-A
    N=D.nullspace()
    Q=B-B*D.pinv()*B
    return [n.T*B for n in N],Q

def allowed(rule,v):
    E,Q=rule
    return all(simplify((a*v)[0])==0 for a in E) and bool(simplify(v.dot(Q*v))>=0)

def cells(rules):
    v=Matrix([1,t])
    polys=set()
    for E,Q in rules.values():
        polys.add(expand(v.dot(Q*v)))
        polys.update((a*v)[0] for a in E)
    roots=sorted({r for f in polys if f!=0 for r in solve(f,t) if r.is_real})
    assert all(bool(a<b) for a,b in zip(roots,roots[1:]))
    reps=[roots[0]-1]+[(a+b)/2 for a,b in zip(roots,roots[1:])]+[roots[-1]+1]
    return [Matrix([1,s]) for s in roots+reps]+[Matrix([0,1])]

start=time.perf_counter()
D=json.load(open('raw.json'))
rules={}
first={}
for name,a,b in json.load(open('inputs.json')):
    if name.startswith('small_') and D[name]['lower'][0]==1:
        rules[name]=conditions(Matrix(a),Matrix(b))
        first[name]=Matrix(D[name]['eliminate'][0]['M']).nullspace()[0]
V=cells(rules)
flags={k:{i for i,v in enumerate(V) if allowed(rule,v)} for k,rule in rules.items()}
reuse={k:{j for j,v in first.items() if allowed(rule,v)} for k,rule in rules.items()}
grid=[Matrix(x) for x in [(1,0),(0,1),(1,1),(1,-1)]]
simple={k:{i for i,v in enumerate(grid) if allowed(rule,v)} for k,rule in rules.items()}
stats=Counter()
pairs=[]
for k,j in itertools.combinations(rules,2):
    common=flags[k]&flags[j]
    weak=simple[k]&simple[j]
    row=[k,j,sorted(common),k in reuse[j],j in reuse[k],sorted(weak)]
    pairs.append(row)
    stats['total']+=1
    stats['one']+=bool(common)
    stats['first']+=row[3]
    stats['either']+=row[3] or row[4]
    stats['coordinate']+=bool(weak&{0,1})
    stats['grid']+=bool(weak)
json.dump([[[str(x) for x in v] for v in V],pairs],open('joint.json','w'))
print(len(rules),len(V),stats,time.perf_counter()-start)
