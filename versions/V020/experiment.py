import json, time, math, itertools as it, statistics as st, sys
from pathlib import Path
import sympy as S
import scipy
from scipy.integrate import quad
from scipy.special import sici
P=Path(__file__).parent
cfg=json.loads((P/'protocol.json').read_text()); y=S.Symbol('y',real=True)
# Integral certificates: inner sin or sinc. Marginal width polynomial is supplied.
def build_cases():
    for f in ('inc','dec','hump'):
        for c in cfg['integrals']['inc_dec']['c']:
            for d,p in (it.product([2],[1,2,4,8]) if f!='hump' else it.product([1,3],[2])):
                for k in ('sinc','sin'):
                    w=c+d*y**p if f=='inc' else c+d*(1-y**p) if f=='dec' else c+4*d*y*(1-y)
                    yield f,c,d,p,k,S.Poly(w,y)

def primitive(w,k):
    # recurrences for int y^j sin(y) dy and int y^j cos(y) dy
    A=-S.cos(y); B=S.sin(y); arr=[A]
    for j in range(1, w.degree()+1):
        A,B=-y**j*S.cos(y)+j*B,y**j*S.sin(y)-j*A
        arr.append(A)
    terms=[]; c0=w.nth(0) if k=='sinc' else 0
    for (j,),c in w.terms():
        if k=='sinc' and j==0: continue
        terms.append(c*arr[j-(k=='sinc')])
    return S.expand(sum(terms))+c0*S.Si(y),int(c0)

def numeric_original(f,c,d,p,k):
    K=(lambda z:sici(z)[0]) if k=='sinc' else (lambda z:-math.cos(z))
    full=K(1)-K(0); evals=0
    def fun(x):
        nonlocal evals
        evals+=1
        z=max(0,min(1,(x-c)/d))
        if f=='inc': return K(1)-K(z**(1/p))
        if f=='dec': return K((1-z)**(1/p))-K(0)
        a=math.sqrt(max(0,1-z)); return K((1+a)/2)-K((1-a)/2)
    v,err=quad(fun,c,c+d,epsabs=1e-10,epsrel=1e-10,limit=200)
    return float(c*full+v),evals+2

def numeric_reverse(f,c,d,p,k):
    evals=0
    def fun(z):
        nonlocal evals
        evals+=1
        w=c+d*z**p if f=='inc' else c+d*(1-z**p) if f=='dec' else c+4*d*z*(1-z)
        return w*(math.sin(z)/z if k=='sinc' and z else (1 if k=='sinc' else math.sin(z)))
    val,err=quad(fun,0,1,epsabs=1e-10,epsrel=1e-10); return val,evals

def integration():
    rows=[]
    for f,c,d,p,k,w in build_cases():
        times={m:[] for m in ['original','reverse','recurrence']}; vals={}; counts={}; certificates=[]
        for rep in range(cfg['integrals']['repetitions']):
            methods=['original','reverse','recurrence']; methods=methods[rep%3:]+methods[:rep%3]
            for method in methods:
                t=time.perf_counter_ns()
                if method=='original': val,count=numeric_original(f,c,d,p,k)
                elif method=='reverse': val,count=numeric_reverse(f,c,d,p,k)
                else:
                    F,c0=primitive(w,k); val=float((F.subs(y,1)-F.subs(y,0)).evalf(18)); count=len(w.terms()); certificates=[str(F),c0]
                times[method].append((time.perf_counter_ns()-t)/1e6); vals[method]=val; counts[method]=count
            assert max(vals.values())-min(vals.values())<1e-8
        F,c0=primitive(w,k); target=w.as_expr()*S.sin(y)/(y if k=='sinc' else 1)
        assert S.simplify(S.diff(F,y)-target)==0
        rows.append(dict(family=f,c=c,d=d,p=p,kernel=k,width=str(w.as_expr()),primitive=certificates[0],Si_coefficient=certificates[1],values=vals,counts=counts,times_ms=times))
    return rows

def graph_case(n):
    edges=list(it.combinations(range(n),2)); idx={e:i for i,e in enumerate(edges)}; M=1<<len(edges)
    bit=lambda a,b:1<<idx[tuple(sorted((a,b)))]
    moves=[]
    for a in range(n):
        for b,c in it.combinations([i for i in range(n) if i!=a],2):
            remove=bit(a,b)|bit(a,c); add=bit(b,c); moves.append((remove,add))
    reachable=bytearray(M); greedy=bytearray(M); good=bytearray(M); groups={}; checks=0; failure=None; collision=None
    for g in sorted(range(M),key=int.bit_count):
        adj=[0]*n
        for i,(a,b) in enumerate(edges):
            if g>>i&1: adj[a]|=1<<b;adj[b]|=1<<a
        deg=[a.bit_count() for a in adj]; goal=max(deg,default=0)<=1
        todo=(1<<n)-1; ok=True
        while todo:
            frontier=todo&-todo; comp=0
            while frontier:
                z=frontier&-frontier;frontier^=z
                if comp&z:continue
                comp|=z;frontier|=adj[z.bit_length()-1]&~comp
            todo &= ~comp; vs=[i for i in range(n) if comp>>i&1]
            if len(vs)>=3 and (all(deg[i]==len(vs)-1 for i in vs) or not any(deg[i]%2 for i in vs)):ok=False
        good[g]=ok
        successors=[(g^r)|a for r,a in moves if g&r==r and not g&a]; checks+=len(moves)
        reachable[g]=goal or any(reachable[h] for h in successors)
        greedy[g]=goal or (bool(successors) and greedy[successors[0]])
        if reachable[g] and not greedy[g] and failure is None: failure=g
        key=tuple(sorted(deg)); d=groups.setdefault(key,{})
        d.setdefault(int(reachable[g]),g)
        if len(d)==2 and collision is None:collision=dict(degrees=key,graphs=dict(d))
    assert reachable==good
    def el(g):return [list(e) for i,e in enumerate(edges) if g>>i&1]
    return dict(n=n,total=M,reachable=sum(reachable),greedy_success=sum(greedy),greedy_failure=sum(reachable)-sum(greedy),move_checks=checks,disagreements=sum(a!=b for a,b in zip(reachable,good)),greedy_witness=None if failure is None else el(failure),degree_collision=None if collision is None else dict(degrees=collision['degrees'],examples={str(k):el(v) for k,v in collision['graphs'].items()}))

def geometry():
    R=S.Rational; u,v,r,s,t=S.symbols('u v r s t',real=True)
    p=t*u+t/r-t;q=t*u+1-t/s
    dx=s*u-p;dy=(s-t)*v;ex=1+r*(u-1)-q;ey=(r-t)*v
    D=-((p-q)*dx+dx**2+dy**2+(1-s)*(s-t)*(u*u+v*v))/dy
    E=-((q-p)*ex+ex**2+ey**2+(1-r)*(r-t)*((u-1)**2+v*v))/ey
    assert S.factor(D-E)==0
    count=0; skipped=0
    for U,V,Rr,Ss in it.product([-1,0,1,2],[1,2],[R(1,4),R(1,2),R(3,4)],[R(1,4),R(1,2),R(3,4)]):
        T=min(Rr,Ss)/2; Pp=S.Matrix([T*U+T/Rr-T,T*V]);Qq=S.Matrix([T*U+1-T/Ss,T*V]); C=S.Matrix([U,V]);B1=Ss*C; A1=S.Matrix([1+Rr*(U-1),Rr*V]);
        if Pp==Qq:skipped+=1;continue
        w=Pp-B1;z=Qq-A1; l=(1-Ss)*(Ss-T)*(U*U+V*V)/w.dot(w); j=(1-Rr)*(Rr-T)*((U-1)**2+V*V)/z.dot(z)
        P1=B1-l*w;Q1=A1-j*z
        # independent exact angle and concyclicity check via determinant, not D-E formula
        for base,pt,cosnum in [(Pp,P1,U),(Qq,Q1,1-U)]:
            a=base-pt;b=C-pt;det=abs(S.det(S.Matrix.hstack(a,b))); assert det>0 and a.dot(b)*V==cosnum*det
        mat=S.Matrix([[a.dot(a),a[0],a[1],1] for a in [Pp,Qq,P1,Q1]]);assert mat.det()==0;count+=1
    return dict(identity=str(S.factor(D-E)),checked=count,skipped=skipped)

def quintic():
    x=S.Symbol('x');f=x**5-x-1;fac={}
    for p in (2,3):
        _,fs=S.factor_list(f,modulus=p);fac[str(p)]=[(str(g),e) for g,e in fs]
        for g,e in fs:
            for d in range(1,S.degree(g,x)//2+1):
                for co in it.product(range(p),repeat=d):
                    h=x**d+sum(co[j]*x**j for j in range(d));assert S.rem(g,h,x,modulus=p)!=0
        assert S.Poly(S.prod(g**e for g,e in fs)-f,x,modulus=p).is_zero
    # 5-cycle and each transposition generate S5
    cyc=(1,2,3,4,0); idt=tuple(range(5));sizes=[]
    for a,b in it.combinations(range(5),2):
        tr=list(idt);tr[a],tr[b]=tr[b],tr[a];tr=tuple(tr);seen={idt};stack=[idt]
        while stack:
            g=stack.pop()
            for h in (cyc,tr):
                z=tuple(g[h[i]] for i in range(5))
                if z not in seen:seen.add(z);stack.append(z)
        sizes.append(len(seen));assert len(seen)==120
    return dict(factors=fac,group_orders=sizes,radical_control='x^5-2 has roots 2^(1/5) times fifth roots of unity')

if __name__=='__main__':
    out={}; start=time.perf_counter(); out['integrals']=integration();print('integration',len(out['integrals']),flush=True)
    out['graph']=[]
    for n in cfg['graph']['n']:
        t=time.perf_counter();r=graph_case(n);r['seconds']=time.perf_counter()-t;out['graph'].append(r);print('graph',r,flush=True)
    out['geometry']=geometry();out['quintic']=quintic();out['environment']={'python':sys.version,'sympy':S.__version__,'scipy':scipy.__version__};out['total_seconds']=time.perf_counter()-start
    (P/'results.json').write_text(json.dumps(out,indent=2));print('done',out['geometry'],out['quintic'],out['total_seconds'])
