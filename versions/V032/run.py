import itertools as it
import json,time,resource
from sympy import Matrix,Poly,QQ,symbols,factorial,expand
X=symbols('x y z')
t=symbols('t')
def poly(f):
    return Poly(f,*X,domain=QQ)
def generic_rank(rows):
    if not rows:
        return 0
    matrix=Matrix([[p.as_expr() for p in row] for row in rows])
    best=0
    for point in [(1,2,3),(3,-2,5),(2,5,-4)]:
        best=max(best,matrix.xreplace(dict(zip(X,point))).rank())
        if best==min(matrix.shape):
            return best
    return matrix.rank()
def kernel(J,d):
    monomials=[e for e in it.product(range(d+1),repeat=3) if sum(e)<=d]
    terms=[Poly.from_dict({e:1},X,domain=QQ) for e in monomials]
    cols=[]
    for j in range(3):
        for term in terms:
            cols.append({(i,e):v for i,row in enumerate(J) for e,v in (term*row[j]).terms() if v})
    keys=sorted(set().union(*cols))
    A=Matrix(len(keys),len(cols),lambda i,j:cols[j].get(keys[i],0))
    vectors=[]
    for v in A.nullspace():
        r=len(terms)
        vectors.append([sum((m*v[j*r+i] for i,m in enumerate(terms)),poly(0)) for j in range(3)])
    return vectors,A.shape
def minors(J):
    if generic_rank(J)==0:
        return [[poly(int(i==j)) for i in range(3)] for j in range(3)]
    matrix=Matrix([[q.as_expr() for q in row] for row in J])
    vectors=[]
    for v in matrix.nullspace():
        from sympy import cancel,fraction,prod
        denominator=prod(fraction(cancel(c))[1] for c in v)
        vectors.append([poly(cancel(c*denominator)) for c in v])
    return vectors
def flow(v,F):
    # Lie series for the coordinate functions, computed simultaneously
    h=list(X)
    term=v
    for step in range(1,8):
        if all(p.is_zero for p in term):
            forward=dict(zip(X,h))
            back={x:p.subs(t,-t) for x,p in forward.items()}
            assert all(expand(f.xreplace(forward)-f)==0 for f in F)
            assert all(expand(p.xreplace(back)-x)==0 for p,x in zip(h,X))
            return [str(p) for p in h]
        if step==7:
            break
        h=[a+t**step*b.as_expr()/factorial(step) for a,b in zip(h,term)]
        term=[sum((p.diff(x)*q for x,q in zip(X,v)),poly(0)) for p in term]
    return None
def solve(values,mode):
    P=list(map(poly,values))
    F=[p.as_expr() for p in P]
    if mode=='signed':
        valid=[]
        for perm in it.permutations(X):
            for signs in it.product([-1,1],repeat=3):
                v=[s*x for s,x in zip(signs,perm)]
                if all(expand(p.xreplace(dict(zip(X,v)))-p)==0 for p in F):
                    valid.append(list(map(str,v)))
        return valid
    J=[[p.diff(x) for x in X] for p in P]
    target=3-generic_rank(J)
    history=[]
    if mode=='minors':
        V=minors(J)
    else:
        for d in ([2] if mode=='full' else range(3)):
            V,shape=kernel(J,d)
            rank=generic_rank(V)
            history.append([d,shape,len(V),rank])
            if rank==target:
                break
    fields=[]
    for v in V:
        assert all(sum((a*b for a,b in zip(row,v)),poly(0)).is_zero for row in J)
        fields.append([list(map(lambda p:str(p.as_expr()),v)),flow(v,F)])
    return dict(target=target,rank=generic_rank(V),fields=fields,history=history)
if __name__=='__main__':
    start=time.perf_counter()
    modes=['incremental','full','minors','signed']
    with open('raw.jsonl','w') as out:
        for name,values,_ in json.load(open('inputs.json')):
            record={}
            for r in range(3):
                for m in modes[r:]+modes[:r]:
                    begin=time.perf_counter()
                    answer=solve(values,m)
                    elapsed=time.perf_counter()-begin
                    result=record.setdefault(m,[answer,[]])
                    assert result[0]==answer
                    result[1].append(elapsed)
            print(json.dumps([name,record]),file=out,flush=True)
            print(name,record['incremental'][0]['history'],flush=True)
    print('seconds and KiB',time.perf_counter()-start,resource.getrusage(0).ru_maxrss)
