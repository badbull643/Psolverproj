"""Investigation only (not the engine): on objects the engine found but could not name, test whether a defining property
(derivative, inverse, simple ODE) is nameable. Laws are development/exposed only."""
import sys, json, glob, numpy as np, warnings, time; warnings.filterwarnings("ignore")
sys.path.insert(0,'/home/claude/v102/code'); import laws_v102 as Z
Y=Z.Y; L=Z.L; Z.apply_v102()
from scipy.interpolate import BSpline
paths={p.split('/')[-2]:p for p in glob.glob('/home/claude/pmlb/datasets/feynman_*/metadata.yaml')}; allp=sorted(paths.values())
def law_item(n):
    i=allp.index(paths[n]); return Y.B.make_law(Y.B.load_law(paths[n]), True), 1000+i
def top_node(n):
    law,s=law_item(n); rng=np.random.default_rng(s); v,y=L.sample(law,rng,50,"train")
    R=Y.V.Reduced(law,v,y,True); b=Y.Budget(10**6, 1e9); return Y.make_top(R,b,np.random.default_rng(1)), R
def numeric_bridge(node, g, h):
    rng=np.random.default_rng(5); Q=Y.rect_values(node,g,h,rng,40)
    Yv=np.r_[Q.ravel(), node.y]; lo,hi=float(Yv.min()), float(Yv.max()); best=None
    for nk in (11,21,31):
        kn=np.quantile(Yv,np.linspace(0,1,nk)); t=np.r_[[lo]*3,kn,[hi]*3]
        Bm=lambda z,t=t: BSpline.design_matrix(np.clip(z,lo,hi),t,3).toarray()
        M=Bm(Q[:,0])+Bm(Q[:,1])-Bm(Q[:,2])-Bm(Q[:,3]); nb=M.shape[1]
        Qo,_=np.linalg.qr(np.c_[np.ones(nb),np.eye(nb)[:,:nb-1]]); P=Qo[:,1:]
        _,sv,Vt=np.linalg.svd(M@P); q=sv[-1]/sv[0]
        if best is None or q<best[0]: best=(q, BSpline(t, P@Vt[-1], 3))
    return best,(lo,hi)
def slice_1d(node, g, n=41):
    b=int(np.argsort(node.y)[len(node.y)//2]); base=node.row(b); us,ys,d=[],[],[]
    for r in np.geomspace(0.25,4,n):
        p=base.copy(); p[g]=base[g]*r
        if not (node.box[g][0]*0.999<=p[g]<=node.box[g][1]*1.001): continue
        yy=Y.call(node,p)
        if yy is None: continue
        p1=p.copy(); p2=p.copy(); h=p[g]*1e-5; p1[g]+=h; p2[g]-=h; a,c=Y.call(node,p1),Y.call(node,p2)
        us.append(p[g]); ys.append(yy); d.append((a-c)/(2*h) if a is not None and c is not None else np.nan)
    return np.array(us),np.array(ys),np.array(d)
def name_it(t, g, tol, label, units=3000):
    ok=np.isfinite(g)&np.isfinite(t); t,g=t[ok],g[ok]
    b=Y.Budget(units, 150); rng=np.random.default_rng(3); t0=time.perf_counter()
    for spec in Y.pool([]):
        if not b.ok(): return f"{label}: no name within budget ({b.used} fits, {time.perf_counter()-t0:.0f}s)"
        r=Y.vp_fit(spec,t,g,rng,b)
        if r is not None and r[3]<tol: return f"{label}: NAMED {Y.spec_str(spec)} theta={np.round(r[0],4).tolist()} err={r[3]:.1e} ({b.used} fits, {time.perf_counter()-t0:.0f}s)"
    return f"{label}: no name in pool ({b.used} fits, {time.perf_counter()-t0:.0f}s)"
def ode_tests(t, g, gp, label):
    ok=np.isfinite(gp)&np.isfinite(g); t,g,gp=t[ok],g[ok],gp[ok]
    s=lambda A: (lambda sv: sv[-1]/sv[0])(np.linalg.svd(A/np.linalg.norm(A,axis=0),compute_uv=False))
    return [f"{label}: linear 1st-order ODE with polynomial coefficients (deg<=2): smallest relative singular value {s(np.column_stack([gp,t*gp,t**2*gp,g,t*g,t**2*g,np.ones_like(t),t])):.1e}",
            f"{label}: autonomous ODE g'=P(g), deg<=3: smallest relative singular value {s(np.column_stack([gp,np.ones_like(g),g,g**2,g**3])):.1e}"]
results={}
def emit(key, lines):
    results[key]=lines; print(key, flush=True); [print("   ",l, flush=True) for l in lines]
    json.dump(results, open('/home/claude/v103probe/naming_probe.json','w'), indent=1)
if __name__ == "__main__":
    for n in ("feynman_I_16_6","feynman_test_10"):
      node,R=top_node(n); prof=Y.profile(node,np.random.default_rng(1)); pair=[p for p,v in prof.items() if v=='quasi'][0]
      (q,spl),(lo,hi)=numeric_bridge(node,*pair); tt=np.linspace(lo+0.02*(hi-lo),hi-0.02*(hi-lo),120); ph=spl(tt); dph=spl.derivative()(tt)
      lines=[f"profile {prof}; numeric bridge quality {q:.1e} on y' in [{lo:.4g},{hi:.4g}]"]
      lines.append(name_it(tt,ph,1e-4,"bridge itself (tol 1e-4)"))
      lines.append(name_it(tt,dph,1e-3,"its DERIVATIVE (tol 1e-3)"))
      if np.all(np.diff(ph)>0) or np.all(np.diff(ph)<0): lines.append(name_it(ph,tt,1e-4,"its INVERSE (tol 1e-4)"))
      lines+=ode_tests(tt,dph,spl.derivative(2)(tt),"derivative psi")
      emit(n, lines)
  for n in ('feynman_II_35_21','feynman_test_1'):
      node,R=top_node(n); keep=Y.relevant(node,np.random.default_rng(1)); prof=Y.profile(node,np.random.default_rng(1))
      print(n,'relevant',keep,'profile',prof, flush=True)
      for g in keep:
          us,ys,d=slice_1d(node,g)
          if len(us)<10: emit(f"{n}:{g}",["slice not measurable"]); continue
          direct=name_it(us,ys,1e-9,f"slice {g} itself")
          if 'NAMED' in direct: emit(f"{n}:{g}",[direct]); continue
          lines=[direct, name_it(us,d,1e-6,f"slice {g} DERIVATIVE (tol 1e-6)")]
          if np.all(np.diff(ys)>0) or np.all(np.diff(ys)<0): lines.append(name_it(ys,us,1e-9,f"slice {g} INVERSE"))
          lines+=ode_tests(us,ys,d,f"slice {g}")
          emit(f"{n}:{g}", lines)
  print("DONE", flush=True)
