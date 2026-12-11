import json,time
from sympy import Matrix,symbols,sympify,expand,solve_poly_system,simplify
X=symbols('x y z')
def recover(values):
    F=Matrix([sympify(g) for g in values])
    J=F.jacobian(X)
    if J.det().expand()==0:
        return None
    for p in [(0,0,0),(1,2,3),(2,5,11),(-3,7,13)]:
        sub=dict(zip(X,p))
        L=J.xreplace(sub)
        if L.det():
            break
    else:
        raise ValueError('no regular sample')
    roots=solve_poly_system(list(F-F.xreplace(sub)),*X,strict=True)
    candidates=[]
    for q in roots:
        if any(v.is_real is False for v in q):
            continue
        assert all(v.is_real for v in q)
        R=J.xreplace(dict(zip(X,q)))
        if R.det()==0:
            continue
        T=Matrix(q)+R.inv()*L*(Matrix(X)-Matrix(p))
        valid=all(simplify(expand(h))==0 for h in F.xreplace(dict(zip(X,T)))-F)
        candidates.append([list(map(str,q)),list(map(str,T)),valid])
    return [p,len(roots),candidates]
if __name__=='__main__':
    rows=json.load(open('inputs.json'))+[['extra',['x**3-x','y','z'],None]]
    answers={}
    for name,F,_ in rows:
        if len(F)!=3:
            continue
        start=time.perf_counter()
        answer=recover(F)
        answers[name]=[answer,time.perf_counter()-start]
        print(name,answer[:2],sum(a[-1] for a in answer[-1]),flush=True)
    json.dump(answers,open('jet.json','w'))
