import json,itertools
from sympy import symbols,Matrix,eye,expand,sympify,diag
x,y,z=symbols('x y z')
X=Matrix([x,y,z])
inputs={name:Matrix(T) if T else eye(3) for name,f,T in json.load(open('inputs.json'))}
def key(F):
    return tuple(expand(p) for p in F)
def group(name):
    if name.startswith('symmetric'):
        return [eye(3)[list(p),:] for p in itertools.permutations(range(3))]
    if name.startswith('double'):
        return [eye(3),diag(-1,1,1)]
    if name.startswith('winding'):
        return [eye(3),diag(-1,-1,1)]
    return [eye(3)]
jets=json.load(open('jet.json'))
times=[0,0]
degrees=[]
for name,(values,record) in json.load(open('lift.json')).items():
    T=inputs.get(name,eye(3))
    linear={key(T.inv()*P*T*X) for P in group(name)}
    assert linear=={key(map(sympify,G)) for q,G,good in jets[name][0][2] if good}
    expected=set()
    for P in group(name):
        a,b,c=T.inv()*P*T*Matrix([x+y*y,y,z])
        expected.add(key([a-b*b,b,c]))
    for i,cap in enumerate(['1','4']):
        (_,hits,reject),elapsed=record[cap]
        times[i]+=elapsed
        got={key(map(sympify,G)) for d,G in hits}
        assert len(got)==len(hits)
        from sympy import Poly
        assert got=={g for g in expected if max(Poly(f,x,y,z).total_degree() for f in g)<=int(cap)}
        if cap=='4':
            degrees.extend(d for d,G in hits)
    print(name,len(expected))
from collections import Counter
print(Counter(degrees),times)
