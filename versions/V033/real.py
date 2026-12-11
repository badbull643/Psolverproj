from conventional import *
from time import perf_counter as clock
from sympy import Rational
def read():return [(s,Matrix(a),Matrix(b)) for s,a,b in json.load(open('bounds.json'))]
def solve(D,Y):
    if not Y.cols:return Y
    x,t=D.gauss_jordan_solve(Y)
    return x.xreplace(dict.fromkeys(t,0))
def discover(A,B):
    D=B-A
    if signs(D)[1]:return None
    n=A.rows
    N=columns(D.nullspace(),n)
    V=columns((N.T*B).nullspace(),n)
    Y=B*V
    d,T=diagonalize(V.T*Y-Y.T*solve(D,Y))
    return V*T[:,[i for i,v in enumerate(d) if v>=0]]
def bits(X):return max([int(abs(y)).bit_length() for x in X for y in x.as_numer_denom()]+[0])
def decode(A,B,H):
    n=A.rows
    M=columns(H.T.nullspace(),n).T
    R=solve(M,eye(M.rows)) if M.rows else zeros(n,0)
    Y=A*H
    C=A-Y*solve(H.T*Y,Y.T) if H.cols else A
    W=R.T*C*R
    assert C==M.T*W*M and signs(C-A)[1]==signs(B-C)[1]==0
    return M,W
def save(name,data):
    with open(name,'w') as f:json.dump(data,f,default=str)
start=clock()
cases=read()
print('read',clock()-start)
g={}
for s,a,b in cases:
    t=clock();h=discover(a,b);g[s]=[None if h is None else h.tolist(),clock()-t]
save('directions.json',g)
print('through freeze',clock()-start)
out={}
for s,a,b in read():
    H,dt=g[s]
    row=out[s]=dict(search=dt)
    if H is not None:
        h=Matrix(H) if H[0] else zeros(a.rows,0)
        t=clock();m,w=decode(a,b,h);row['decode']=clock()-t
        t=clock();end=a.col_join(b).rank();row['endpoint_time']=clock()-t
        row.update(rank=m.rows,M=m.tolist(),W=w.tolist(),endpoint=end,bits=max(map(bits,[h,m,w])))
    else:row['rank']=-1
    t=clock();base=eliminate(a,b);row['base_time']=clock()-t
    assert row['rank']==base['rank']
    if H is not None:row['basebits']=max(bits(Matrix(base[k])) if base[k] else 0 for k in ['C','M','weights'])
    row['baseline']=base
save('real.json',out)
for k in ['search','decode','base_time','endpoint_time']:print(k,sum(r.get(k,0) for r in out.values()))
for k in ['bits','basebits']:print(k,max(r.get(k,0) for r in out.values()))
print(len(out),sum(r['rank']>=0 for r in out.values()),sum(r.get('endpoint',-1)>r['rank'] for r in out.values()),clock()-start,resource.getrusage(0).ru_maxrss)
