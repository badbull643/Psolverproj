import json,time,statistics,itertools,math
from collections import Counter
from sympy import symbols,Matrix,sympify,expand,QQ,Poly,eye
from sympy.polys.matrices import DomainMatrix
X=symbols('x y z')
t=symbols('t')
def rank(M):
    return DomainMatrix.from_Matrix(M.applyfunc(expand)).rank()
def check_flow(fields,F,J):
    good=0
    for v,g in fields:
        v=Matrix(list(map(sympify,v)))
        assert (J*v).applyfunc(expand).is_zero_matrix
        if g:
            phi=Matrix(list(map(sympify,g)))
            assert phi.subs(t,0)==Matrix(X)
            assert (phi.diff(t)-phi.jacobian(X)*v).applyfunc(expand).is_zero_matrix
            # The transport equation with initial data X uniquely fixes the formal flow.
            good+=1
    return good
def dimension(J,d):
    # Build coefficient equations by multiplication of scalar expressions
    terms=[math.prod(factors) for factors in itertools.combinations_with_replacement((1,)+X,d)]
    blocks=[]
    for row in J.tolist():
        cols=[Poly(expand(p*m),*X).as_dict() for p in row for m in terms]
        blocks.extend([[c.get(key,0) for c in cols] for key in set().union(*cols)])
    return len(terms)*3-(DomainMatrix.from_Matrix(Matrix(blocks)).rank() if blocks else 0)
if __name__=='__main__':
    start=time.perf_counter()
    D=dict(map(json.loads,open('raw.jsonl')))
    R=json.load(open('transport.json'))
    jet=json.load(open('jet.json'))
    stats=Counter()
    for k,values,T in json.load(open('inputs.json')):
        F=Matrix(list(map(sympify,values)))
        J=F.jacobian(X)
        if T:
            assert Matrix(T).det()==1
        target=3-rank(J)
        stats['positive_target']+=target>0
        stats['signed_seconds']+=statistics.median(D[k]['signed'][1])
        for v in D[k]['signed'][0]:
            assert (F.xreplace(dict(zip(X,map(sympify,v))))-F).applyfunc(expand).is_zero_matrix
        for m in ['incremental','full','minors','primitive']:
            if m=='primitive':
                fields,elapsed=R[k]
            else:
                r,times=D[k][m]
                elapsed=statistics.median(times)
                fields=r['fields']
                assert r['target']==target
                for degree,shape,size,generic in r['history']:
                    assert dimension(J,degree)==size
            V=Matrix([list(map(sympify,v)) for v,g in fields])
            attained=rank(V) if fields else 0
            if m!='primitive':
                assert attained==r['rank']
            good=check_flow(fields,F,J)
            stats[m+' time']+=elapsed
            stats[m+' span']+=int(attained==target and target>0)
            stats[m+' field']+=len(fields)
            stats[m+' finite']+=good
            stats[m+' cases']+=int(good>0)
        if k in jet:
            p,n,answers=jet[k][0]
            for q,g,valid in answers:
                phi=Matrix(list(map(sympify,g)))
                assert phi.jacobian(X).det()!=0
                assert bool((F.xreplace(dict(zip(X,phi)))-F).applyfunc(expand).is_zero_matrix)==valid
        print(k,flush=True)
    assert len(D)==len(R)==40
    print(stats,'audit time',time.perf_counter()-start)
