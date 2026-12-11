import itertools as it
import json, time, resource, statistics
from sympy import Matrix, Poly, QQ, symbols, Rational, eye
X=symbols('x y z')
def poly(expr):
    return Poly(expr,*X,domain=QQ)
def mon(e):
    return Poly.from_dict({tuple(e):1},X,domain=QQ)
def leading(p):
    return p.terms(order='grlex')[0]
def without_constant(p):
    return p-poly(p.TC())

def reduce_system(rows,expressions):
    B=Matrix(rows)
    F=[poly(p) for p in expressions]
    kernel=B.T.nullspace()
    if len(kernel)!=1 or B.rank()!=B.cols:
        return 'unknown',None
    v=kernel[0]
    if all(t<=0 for t in v):
        v=-v
    if min(v)<=0:
        return 'unknown',None
    slack=-sum((p*t for p,t in zip(F,v)),poly(0))
    if slack.total_degree()>0:
        return 'unknown',None
    if slack.TC()<0:
        return 'impossible',None
    indices=B.T.rref()[1]
    inverse=B[list(indices),:].inv()
    W=[sum((F[j]*c for j,c in zip(indices,row)),poly(0)) for row in inverse.tolist()]
    for row,p in zip(rows,F):
        gap=sum((q*c for q,c in zip(W,row)),poly(0))-p
        assert gap.total_degree()==0 and gap.TC()>=0
    return 'ok',W

def derivatives(W):
    return [[f.diff(x) for x in X] for f in W]

def linear_rank(D):
    columns=[]
    for j in range(len(X)):
        columns.append({(i,e):v for i,row in enumerate(D) for e,v in row[j].terms() if v})
    keys=sorted(set().union(*columns))
    return Matrix([[c.get(k,0) for c in columns] for k in keys]).rank() if keys else 0

def wedge(a,b):
    return [a[i]*b[j]-a[j]*b[i] for i,j in it.combinations(range(3),2)]

def basis(d):
    return [mon(e) for e in it.product(range(d+1),repeat=3) if 0<sum(e)<=d]

def kernels(grad,d):
    terms=basis(d)
    cols=[]
    for row in derivatives(terms):
        cols.append({(j,e):v for j,p in enumerate(wedge(grad,row)) for e,v in p.terms() if v})
    keys=sorted(set().union(*cols))
    M=Matrix([[col.get(key,0) for col in cols] for key in keys])
    return [sum((c*p for c,p in zip(vec,terms)),poly(0)) for vec in M.nullspace()]

def extract(f,d):
    # A monic inner polynomial with zero constant is forced above the next outer power.
    e,c=leading(f)
    power=f.total_degree()//d
    if any(j%power for j in e):
        return None
    top=[j//power for j in e]
    h=mon(top)
    for _ in range(len(basis(d))+1):
        r=f-h**power*c
        if r.is_zero or r.total_degree()<=(power-1)*d:
            return h
        u,b=leading(r)
        correction=[j-(power-1)*k for j,k in zip(u,top)]
        if min(correction)<0:
            return None
        h+=mon(correction)*(b/(power*c))
    raise AssertionError('root iteration bound')

def decode(f,h):
    d=h.total_degree()
    coeff={}
    while f.total_degree()>0:
        power,rem=divmod(f.total_degree(),d)
        if rem:
            return None
        g=h**power
        if leading(f)[0]!=leading(g)[0]:
            return None
        c=leading(f)[1]/leading(g)[1]
        coeff[power]=str(c)
        f-=g*c
    coeff[0]=str(f.TC())
    return coeff

def search(W,mode):
    D=derivatives(W)
    rank=linear_rank(D)
    if not rank:
        return dict(status='constant',rank=0,answers=[str(w.TC()) for w in W])
    F=[f for f in W if f.total_degree()>0]
    f=min(F,key=lambda q:q.total_degree())
    grad=derivatives([f])[0]
    trace=[]
    if mode=='jacobian' and any(not p.is_zero for row in D for p in wedge(grad,row)):
        return dict(status='independent',rank=rank,trace=trace)
    for d in range(1,5):
        if any(q.total_degree()%d for q in F):
            trace.append([d,'degree'])
            continue
        if mode=='jacobian':
            candidates=kernels(grad,d)
        elif mode=='root':
            candidates=[extract(f,d)]
        else:
            candidates=[b for b in basis(d) if b.total_degree()==d]
        trace.append([d,len(candidates)])
        for h in candidates:
            if h is None:
                continue
            decoder=[decode(q,h) for q in W]
            if None not in decoder:
                for q,r in zip(W,decoder):
                    assert q==sum((h**j*Rational(c) for j,c in r.items()),poly(0))
                return dict(status='found',rank=rank,h=str(h.as_expr()),decoder=decoder,trace=trace,degree=d)
    return dict(status='miss',rank=rank,trace=trace)

if __name__=='__main__':
    start=time.perf_counter()
    inputs=json.load(open('inputs.json'))
    modes=['monomial','root','jacobian']
    raw={}
    for name,B,f in inputs:
        record={'prep':[]}
        for r in range(3):
            t=time.perf_counter()
            status,W=reduce_system(B,f)
            record['prep'].append(time.perf_counter()-t)
            record['status']=status
            if W is None:
                continue
            record['W']=[str(w.as_expr()) for w in W]
            for mode in modes[r:]+modes[:r]:
                t=time.perf_counter()
                result=search(W,mode)
                elapsed=time.perf_counter()-t
                saved=record.setdefault(mode,[result,[]])
                assert saved[0]==result
                saved[1].append(elapsed)
        raw[name]=record
        print(name,status,[record[m][0]['status'] for m in modes if m in record],flush=True)
    json.dump(raw,open('raw.json','w'))
    print('prep',sum(statistics.median(x['prep']) for x in raw.values()))
    for m in modes:
        print(m,sum(statistics.median(x[m][1]) for x in raw.values() if m in x))
    print(time.perf_counter()-start,resource.getrusage(0).ru_maxrss)
