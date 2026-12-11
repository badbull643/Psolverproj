import json,time,itertools
from sympy import symbols,Matrix,Poly,expand,sympify,solve_poly_system,QQ
X=symbols('x y z')
def compose(F,G):
    return F.xreplace(dict(zip(X,G))).applyfunc(expand)
def homogeneous(f,k):
    return sum(c*x**i*y**j*z**l for (i,j,l),c in Poly(f,*X).terms() if i+j+l==k)
x,y,z=X
def lift(F,J,p,q,cap):
    # Local variable is the displacement from p.
    G=Matrix(q)
    R=J.xreplace(dict(zip(X,q))).inv()
    target=compose(F,Matrix(p)+Matrix(X))
    for k in range(1,cap+1):
        discrepancy=target-compose(F,G)
        G+=R*discrepancy.applyfunc(lambda f:homogeneous(f,k))
        if compose(F,G)==target:
            return compose(G,Matrix(X)-Matrix(p)),k
    return None,None

def solve(values,cap):
    F=Matrix(list(map(sympify,values)))
    J=F.jacobian(X)
    for p in [(0,0,0),(1,2,3),(2,5,11),(-3,7,13)]:
        sub=dict(zip(X,p))
        if J.xreplace(sub).det():
            break
    assert J.xreplace(sub).det()
    roots=solve_poly_system(list(F-F.xreplace(sub)),*X,strict=True)
    hits=[]
    rejected=[]
    for q in roots:
        if any(a.is_real is False for a in q):
            continue
        assert all(a.is_real for a in q)
        if J.xreplace(dict(zip(X,q))).det()==0:
            continue
        G,d=lift(F,J,p,q,cap)
        if G is None:
            rejected.append(list(map(str,q)))
            continue
        H,_=lift(F,J,q,p,cap)
        assert H is not None and compose(H,G)==Matrix(X) and compose(G,H)==Matrix(X)
        assert compose(F,G)==F
        hits.append([d,list(map(str,G))])
    return [p,hits,rejected]

if __name__=='__main__':
    rows=json.load(open('inputs.json'))+[['extra',['x**3-x','y','z'],None]]
    results={}
    for name,values,_ in rows:
        if len(values)!=3:
            continue
        transformed=list(map(str,compose(Matrix(list(map(sympify,values))),Matrix([x+y*y,y,z]))))
        record={}
        for cap in (1,4):
            start=time.perf_counter()
            answer=solve(transformed,cap)
            record[cap]=[answer,time.perf_counter()-start]
        results[name]=[transformed,record]
        print(name,[d for d,_ in record[4][0][1]],len(record[4][0][2]),flush=True)
    json.dump(results,open('lift.json','w'))
