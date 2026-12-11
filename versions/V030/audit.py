import json,time,itertools
from collections import Counter
from sympy import Matrix,Poly,symbols,expand,diff,Rational,sympify
X=symbols('x y z')
start=time.perf_counter()
totals=Counter()

def audit(B,f,answers):
    B=Matrix(B)
    F=Matrix([sympify(g) for g in f])
    weights=B.T.nullspace()[0]
    assert min(weights)>0 and B.rank()==2
    assert expand(weights.dot(F))<=0
    # independent least-squares left inverse for nonconstant part
    base=(B.T*B).inv()*B.T*F
    G=base.jacobian(X).applyfunc(expand)
    matrix=Matrix.vstack(*(G.subs(dict(zip(X,pt))) for pt in [(0,0,0),(1,2,3),(2,-1,5),(-1,4,0),(2,1,0),(0,1,1)]))
    for direction in matrix.nullspace():
        assert (G*direction).applyfunc(expand)==Matrix.zeros(2,1)
    for answer in answers:
        if 'rank' in answer:
            assert answer['rank']==matrix.rank()
        if 'h' in answer:
            h=sympify(answer['h'])
            W=Matrix([sum(Rational(c)*h**int(k) for k,c in terms.items()) for terms in answer['decoder']])
            assert all(not v.free_symbols and v>=0 for v in (B*W-F).applyfunc(expand))
            totals['identities']+=1
        elif answer['status']=='constant':
            assert min((B*Matrix(list(map(Rational,answer['answers'])))-F).applyfunc(expand))>=0
            totals['constant']+=1
        elif answer['status']=='independent':
            assert any(expand(G[:,[i,j]].det())!=0 for i,j in itertools.combinations(range(3),2))
            totals['obstructions']+=1

D=json.load(open('raw.json'))
for name,B,F in json.load(open('inputs.json')):
    r=D[name]
    if r['status']=='ok':
        audit(B,F,[r[m][0] for m in ['root','jacobian','monomial']])
        assert r['root'][0].get('degree')==r['jacobian'][0].get('degree')
    elif r['status']=='impossible':
        assert expand(sum(map(sympify,F)))>0
    else:
        assert name in ['free','partial','variable_slack']
for B,F,answers,_ in json.load(open('follow.json')).values():
    audit(B,F,answers)
print(totals,time.perf_counter()-start)
