from itertools import product
from random import Random
from sympy import Matrix,diag,zeros
import json

def generate():
    yield 'blind',-diag(1,2),diag(2,1)
    yield 'isotropic',diag(1,-1),diag(1,-1)
    yield 'coupled',Matrix([[0,1],[1,-1]]),Matrix([[0,1],[1,1]])
    yield 'rotated',Matrix([[1,2],[2,1]]),Matrix([[2,2],[2,2]])
    yield 'impossible',diag(2,-1),diag(1,3)
    small=[Matrix([[a,b],[b,c]]) for a,b,c in product([-1,0,1],repeat=3)]
    for i,A in enumerate(small):
        for j,B in enumerate(small):
            D=B-A
            if D[0,0]>=0 and D[1,1]>=0 and D.det()>=0:
                yield f'small_{i}_{j}',A,B
    rng=Random(3109)
    for n in [3,4,6,8]:
        for j in range(12):
            def random_matrix(m):
                return Matrix(n,m,lambda i,k:rng.randint(-3,3))
            Q=random_matrix(n)
            A=Q+Q.T
            P=random_matrix(n if j%2 else n//2)
            D=P*P.T
            if j%2:
                D+=diag(*([1]*n))
            if j in (2,3,6,7):
                A-=D
                D=2*D
            yield f'dense_{n}_{j}',A,A+D
if __name__=='__main__':
    rows=[[k,A.tolist(),B.tolist()] for k,A,B in generate()]
    json.dump(rows,open('inputs.json','w'),default=int)
