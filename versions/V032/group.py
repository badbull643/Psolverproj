import itertools,json,time
from sympy import Matrix,sympify,symbols
X=symbols('x y z')
def closure(gens,table,identity):
    group={identity}
    frontier=[identity]
    for i in frontier:
        for j in gens:
            k=table[i][j]
            if k not in group:
                group.add(k)
                frontier.append(k)
    return group
start=time.perf_counter()
out={}
for name,(_,r) in json.load(open('lift.json')).items():
    p,hits,_=r['4'][0]
    maps=[Matrix(list(map(sympify,g))) for _,g in hits]
    def evaluate(g,q):
        return tuple(g.xreplace(dict(zip(X,q))))
    pts=[evaluate(g,p) for g in maps]
    assert len(set(pts))==len(pts)
    identity=pts.index(tuple(p))
    table=[[pts.index(evaluate(g,q)) for q in pts] for g in maps]
    indices=range(len(maps))
    assert all(sorted(row)==list(indices) for row in table)
    assert all(table[table[i][j]][k]==table[i][table[j][k]] for i,j,k in itertools.product(indices,repeat=3))
    gens=next(J for size in range(len(maps)+1) for J in itertools.combinations(indices,size) if len(closure(J,table,identity))==len(maps))
    out[name]=[table,identity,gens]
    print(name,gens,all(table[i][j]==table[j][i] for i,j in itertools.product(indices,repeat=2)))
json.dump(out,open('group.json','w'))
print(time.perf_counter()-start)
