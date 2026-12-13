"""Investigation only: exact bridge values from a web 'ladder' (Thomsen/Reidemeister construction) and naming by the recurrence
the ladder satisfies. Ladder: fix a0,a1,b0; y0=f(a0,b0). Repeat: y_{k+1}=f(a1,b_k) where b_k solves f(a0,b_k)=y_k.
If f = F(g(a)+h(b)) then phi=F^-1 satisfies phi(y_{k+1}) = phi(y_k) + [g(a1)-g(a0)] exactly."""
import sys, numpy as np, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/claude/v103probe"); import probe_lib as P
from scipy.optimize import brentq
Y=P.Y; L=P.L
def ladder(node, g, h, steps=40, ratio=1.06):
    b=int(np.argsort(node.y)[len(node.y)//2]); base=node.row(b)
    def f(a, bb):
        p=base.copy(); p[g]=a; p[h]=bb; return Y.call(node,p)
    a0=base[g]; a1=a0*ratio; bk=base[h]; ys=[f(a0,bk)]
    for k in range(steps):
        yn=f(a1,bk)
        if yn is None: break
        ys.append(yn)
        grid=bk*np.geomspace(0.5,2.0,41); vals=[f(a0,z) for z in grid]; roots=[]
        for i in range(40):
            if vals[i] is not None and vals[i+1] is not None and (vals[i]-yn)*(vals[i+1]-yn)<0:
                roots.append(brentq(lambda z: f(a0,z)-yn, grid[i], grid[i+1], xtol=1e-15, rtol=1e-15))
        if len(roots)!=1: break
        bk=roots[0]
    return np.array(ys)
def guess_recurrence(ys, deg=1, label=""):
    x, z = ys[:-1], ys[1:]
    mons=[(i,j) for i in range(deg+1) for j in range(deg+1)]           # z^i x^j, i,j<=deg : Mobius when deg=1
    A=np.column_stack([z**i*x**j for i,j in mons]); A=A/np.linalg.norm(A,axis=0); _,sv,Vt=np.linalg.svd(A)
    v=Vt[-1]/np.max(np.abs(Vt[-1]))
    return f"{label}: {len(ys)} exact ladder points; bilinear relation P(y_k, y_k+1)=0 rel. singular value {sv[-1]/sv[0]:.1e} (next {sv[-2]/sv[0]:.1e}); coefficients {np.round(v,4).tolist()}"
def _main():
    pass
if __name__ == "__main__":
    out=[]
    law=[l for l in L.LAWS if l['name'].startswith('relativistic velocity')][0]; s=100+L.LAWS.index(law)
    rng=np.random.default_rng(s); v,y=L.sample(law,rng,50,"train"); R=Y.V.Reduced(law,v,y,True); node=Y.make_top(R,Y.Budget(10**6,1e9),np.random.default_rng(1))
    for nm,nd in (("V96 velocity addition",node),("I_16_6",P.top_node('feynman_I_16_6')[0]),("test_10",P.top_node('feynman_test_10')[0])):
        for (g,h) in ((0,1),(1,0)):
            ys=ladder(nd,g,h)
            if len(ys)>=6: out.append(guess_recurrence(ys,1,f"{nm} ladder along input {g}"))
            else: out.append(f"{nm} ladder along input {g}: only {len(ys)} points inside the data box")
    for o in out: print(o, flush=True)
