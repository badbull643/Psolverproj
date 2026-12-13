"""Investigation only: D-algebraic guessing of order 1, i.e. a polynomial relation P(t, g, g') = 0 of low degree, found as the
null vector of a monomial matrix. Exact slice data (oracle derivatives) and numeric bridges (spline derivatives)."""
import sys, json, glob, itertools, numpy as np, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/claude/v103probe"); import probe_lib as P
Y=P.Y; L=P.L
def dalg(t, g, gp, deg_t=2, deg_g=2, deg_d=1, label=""):
    ok=np.isfinite(t)&np.isfinite(g)&np.isfinite(gp); t,g,gp=t[ok],g[ok],gp[ok]
    mons=[(i,j,k) for i in range(deg_t+1) for j in range(deg_g+1) for k in range(deg_d+1) if i+j+k<=deg_t+deg_g]
    A=np.column_stack([t**i*g**j*gp**k for i,j,k in mons]); A=A/np.linalg.norm(A,axis=0)
    _,sv,Vt=np.linalg.svd(A); v=Vt[-1]; v=v/np.max(np.abs(v)); rel=sv[-1]/sv[0]
    terms=" + ".join(f"{c:.3g}*t^{i}g^{j}g'^{k}" for (i,j,k),c in zip(mons,v) if abs(c)>1e-3)
    return f"{label}: rel. singular value {rel:.1e} (next {sv[-2]/sv[0]:.1e}); relation ~ {terms[:160]}"
out=[]
# tanh slice (exact oracle data)
node,R=P.top_node('feynman_II_35_21'); us,ys,d=P.slice_1d(node,0,61)
out.append(dalg(us,ys,d,label="II_35_21 slice (tanh), exact data"))
# bridges: velocity addition (control: has a name), test_10, I_16_6 - use psi = phi' and psi' from the spline
import laws_v102 as Z
for n in ('V96','feynman_test_10','feynman_I_16_6'):
    if n=='V96':
        law=[l for l in L.LAWS if l['name'].startswith('relativistic velocity')][0]; s=100+L.LAWS.index(law)
        rng=np.random.default_rng(s); v,y=L.sample(law,rng,50,"train"); R=Y.V.Reduced(law,v,y,True); node=Y.make_top(R,Y.Budget(10**6,1e9),np.random.default_rng(1))
    else: node,R=P.top_node(n)
    (q,spl),(lo,hi)=P.numeric_bridge(node,0,1); tt=np.linspace(lo+0.05*(hi-lo),hi-0.05*(hi-lo),150)
    psi=spl.derivative()(tt); dpsi=spl.derivative(2)(tt)
    out.append(dalg(tt,psi,dpsi,label=f"{n} bridge derivative psi (spline, quality {q:.1e}, y' in [{lo:.3g},{hi:.3g}])"))
    out.append(dalg(tt,psi,dpsi,deg_t=0,deg_g=3,deg_d=1,label=f"{n} psi, autonomous only"))
for o in out: print(o, flush=True)
json.dump(out, open('/home/claude/v103probe/dalg_probe.json','w'), indent=1)
