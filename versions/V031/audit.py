import json, time, statistics, itertools
from collections import Counter
from sympy import Matrix, Rational, diag, eye, zeros

def variations(coeff):
    s=[c>0 for c in coeff if c]
    return sum(i!=j for i,j in zip(s,s[1:]))

def inertia(H):
    # All roots real. Descartes sign changes count positive and negative roots exactly.
    c=H.charpoly().all_coeffs()
    return variations(c),variations([(-1)**j*x for j,x in enumerate(c)])

def check_coordinate(A,B,J):
    n=A.rows
    E=eye(n)
    U=E[:,[i for i in range(n) if i not in J]]
    common=E[:,list(J)]
    O=zeros(n,U.cols)
    T=Matrix.vstack(Matrix.hstack(common,U,O),Matrix.hstack(common,O,U))
    return inertia(T.T*diag(-A,B)*T)[1]==0

t=time.perf_counter()
data=json.load(open('inputs.json'))
raw=json.load(open('raw.json'))
assert len(raw)==len(data)
for group in ['named','small','dense']:
    count=Counter()
    times=Counter()
    for name,a,b in data:
        if (name.split('_')[0] if '_' in name else 'named')!=group:
            continue
        A,B=Matrix(a),Matrix(b)
        n=A.rows
        r=raw[name]
        count['cases']+=1
        for m,(answer,dts) in [(m,v) for m,v in r.items() if m!='simple']:
            if answer is not None:
                times[m]+=statistics.median(dts)
        k=-1 if inertia(B-A)[1] else inertia(A)[0]+inertia(B)[1]
        e=r['eliminate'][0]
        assert k==e['rank']==r['lower'][0]
        if 'coordinates' in r:
            size,J,trials=r['coordinates'][0]
            count['coordinate cases']+=1
            count['mask trials']+=trials
            if k>=0:
                assert size==len(J) and size>=k and check_coordinate(A,B,J)
                if size>k:
                    count['coordinate gain']+=1
                    for indices in itertools.combinations(range(n),size-1):
                        assert not check_coordinate(A,B,indices)
            else:
                assert size==-1
        if k<0:
            count['impossible']+=1
            continue
        C=Matrix(e['C']).applyfunc(Rational)
        M=Matrix(e['M']).applyfunc(Rational) if k else zeros(0,n)
        assert C==C.T and C.rank()==k and M.shape==(k,n)
        assert M.T*diag(*map(Rational,e['weights']))*M==C
        assert not inertia(C-A)[1] and not inertia(B-C)[1]
        H=A
        for vector in e['trace']:
            v=Matrix(list(map(Rational,vector)))
            y=H*v
            Z=H-y*y.T/v.dot(y)
            assert not inertia(Z-H)[1] and not inertia(B-Z)[1] and Z.rank()==H.rank()-1
            H=Z
            count['steps']+=1
        assert H==C
        count['zero']+=int(k==0)
        count['beats simple']+=int(k<min(r['simple']))
        count['rank reduction']+=min(r['simple'])-k
        count['singular']+=int((B-A).det()==0)
        count['bits']=max(count['bits'],max(max(int(x.p).bit_length(),int(x.q).bit_length()) for x in list(C)+list(M)))
        spec=r['spectral'][0]
        if spec:
            count['spectral']+=1
            count['mismatch']+=int(spec[0]!=k or min(spec[1:]) < -1e-7)
    print(group,dict(count),dict(times))
print('audit seconds',time.perf_counter()-t)
