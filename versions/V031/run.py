import itertools, json, time, resource
from sympy import Matrix, eye, zeros
import numpy as np
from scipy.linalg import eigh

def columns(vectors,n):
    return Matrix.hstack(*vectors) if vectors else zeros(n,0)

def diagonalize(H):
    # Column operations on a basis give rational congruence, including zero pivots.
    n=H.rows
    T=eye(n)
    for k in range(n):
        j=next((j for j in range(k,n) if H[j,j]),None)
        if j is None:
            pair=next(((i,j) for i in range(k,n) for j in range(i+1,n) if H[i,j]),None)
            if pair is None:
                break
            i,j=pair
            T[:,j]+=T[:,i]
            H[:,j]+=H[:,i]
            H[j,:]+=H[i,:]
        H.col_swap(k,j)
        H.row_swap(k,j)
        T.col_swap(k,j)
        rest=H[k,k+1:]/H[k,k]
        if k+1<n:
            T[:,k+1:]-=T[:,k]*rest
            H[k+1:,k+1:]-=H[k+1:,k]*rest
            H[k,k+1:]=zeros(1,n-k-1)
            H[k+1:,k]=zeros(n-k-1,1)
    return [H[i,i] for i in range(n)],T

def signs(H):
    values,_=diagonalize(H.copy())
    return sum(1 for v in values if v>0),sum(1 for v in values if v<0)

def lower(A,B):
    if signs(B-A)[1]:
        return -1
    return signs(A)[0]+signs(B)[1]

def eliminate(A,B):
    target=lower(A,B)
    if target<0:
        return {'rank':-1}
    C=A.copy()
    trace=[]
    n=A.rows
    while C.rank()>target:
        D=B-C
        N=columns(D.nullspace(),n)
        V=columns((N.T*C).nullspace(),n)
        Y=C*V
        solution,params=D.gauss_jordan_solve(Y)
        Z=solution.xreplace(dict.fromkeys(params,0))
        values,T=diagonalize(V.T*Y+Y.T*Z)
        j=next(i for i,v in enumerate(values) if v<0 or (v==0 and any(Y*T[:,i])))
        direction=V*T[:,j]
        y=C*direction
        denom=-direction.dot(y)
        assert denom>0
        C+=y*y.T/denom
        trace.append([str(t) for t in direction])
    values,T=diagonalize(C.copy())
    indices=[i for i,v in enumerate(values) if v]
    M=T.inv()[indices,:]
    assert C==M.T*Matrix.diag(*(values[i] for i in indices))*M
    assert signs(C-A)[1]==signs(B-C)[1]==0
    return dict(rank=target,trace=trace,C=C.tolist(),M=M.tolist(),weights=[values[i] for i in indices])

def coordinates(A,B):
    # Violating pair x,y must agree on measured coordinates.
    n=A.rows
    trials=0
    for size in range(n+1):
        for J in itertools.combinations(range(n),size):
            trials+=1
            U=eye(n)[:,[i for i in range(n) if i not in J]]
            H=(B-A).row_join(B*U).col_join((U.T*B).row_join(U.T*B*U))
            if not signs(H)[1]:
                return [size,J,trials]
    return [-1,[],trials]

def spectral(A,B):
    if signs(B-A)!=(A.rows,0):
        return None
    a=np.array(A,dtype=float)
    D=np.array(B-A,dtype=float)
    w,Q=eigh(a,D)
    vals=np.where(w>0,w,np.minimum(w+1,0))
    C=D@Q@np.diag(vals)@Q.T@D
    return [int(sum(abs(vals)>1e-8)),float(np.linalg.eigvalsh(C-a).min()),float(np.linalg.eigvalsh(a+D-C).min())]

def main():
    start=time.perf_counter()
    rows=json.load(open('inputs.json'))
    results={}
    for name,a,b in rows:
        A,B=Matrix(a),Matrix(b)
        methods=[lower,eliminate,spectral]
        if A.rows<=6:
            methods.append(coordinates)
        record={}
        for r in range(3):
            for method in methods[r:]+methods[:r]:
                t=time.perf_counter()
                answer=method(A,B)
                dt=time.perf_counter()-t
                saved=record.setdefault(method.__name__,[answer,[]])
                assert saved[0]==answer
                saved[1].append(dt)
        record['simple']=[A.rank(),B.rank(),(A+B).rank()]
        results[name]=record
    json.dump(results,open('raw.json','w'),default=str)
    print(len(results),time.perf_counter()-start,resource.getrusage(0).ru_maxrss)
if __name__=='__main__':
    main()
