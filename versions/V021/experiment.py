import json,time,random,statistics,pathlib,warnings,sys,platform
import sympy as s
from sympy.abc import x
from sympy.core.cache import clear_cache
from sympy.integrals.rationaltools import ratint,ratint_ratpart
from sympy.combinatorics.galois import S5TransitiveSubgroups,S6TransitiveSubgroups
from sympy.polys.numberfields import galois_group
from sympy.utilities.exceptions import SymPyDeprecationWarning
warnings.filterwarnings('ignore',category=SymPyDeprecationWarning)
P=json.loads(pathlib.Path('protocol.json').read_text())
def parts(f):
 a,b=f.as_numer_denom();p,q=s.Poly(a,x,domain='QQ'),s.Poly(b,x,domain='QQ');d,p=p.div(q);R=d.integrate().as_expr()
 if p.is_zero:return R,s.S.Zero
 g,h=ratint_ratpart(p,q,x);return s.cancel(R+g),s.cancel(h)
def integral(f,method):
 if method=='direct':
  F=ratint(f,x,real=True);return {'primitive':str(F),'rational':bool(F.is_rational_function(x)),'path':'full'}
 R,H=parts(f);F=R if H==0 else (ratint(f,x,real=True) if method=='preflight' else R+ratint(H,x,real=True))
 return {'primitive':str(F),'rational':H==0,'rational_part':str(R),'remainder':str(H),'path':'rational' if H==0 else 'restart' if method=='preflight' else 'reuse'}
def cycle_type(g):
 lens=list(map(len,g.cyclic_form));return tuple(sorted(lens+[1]*(g.size-sum(lens))))
def catalogue():
 C={}
 for n,Enum in [(5,S5TransitiveSubgroups),(6,S6TransitiveSubgroups)]:
  C[n]={}
  for G in Enum:
   g=G.get_perm_group();C[n][G.name]={'types':sorted({cycle_type(e) for e in g.generate_schreier_sims()}),'solvable':bool(g.is_solvable),'even':all(e.is_even for e in g.generators),'order':int(g.order())}
 return C
def radical(f,method,C):
 n=f.degree();assert f.is_monic and f.is_irreducible and n in (5,6)
 trace=[];even=None;candidates=list(C[n]) if C else []
 if method!='direct':
  if method=='modular_discriminant':
   disc=int(f.discriminant());even=disc>=0 and s.integer_nthroot(disc,2)[1];candidates=[g for g in candidates if C[n][g]['even']==even]
  for p in P['prime_menu']:
   fp=s.Poly(f.as_expr(),x,modulus=p)
   if fp.gcd(fp.diff()).degree()!=0:
    trace.append({'p':p,'bad':True});continue
   unit,fac=fp.factor_list();typ=tuple(sorted(q.degree() for q,m in fac for _ in range(m)));candidates=[g for g in candidates if typ in C[n][g]['types']];assert candidates
   trace.append({'p':p,'type':typ,'unit':int(unit),'factors':[[[int(v) for v in q.all_coeffs()],m] for q,m in fac],'candidates':candidates[:]})
   labels={C[n][g]['solvable'] for g in candidates}
   if len(labels)==1:return {'solvable':labels.pop(),'path':'diagnostic','trace':trace,'even':even,'candidates':candidates}
 G,alt=galois_group(f,by_name=True)
 return {'solvable':bool(G.get_perm_group().is_solvable),'group':G.name,'path':'full' if method=='direct' else 'fallback','trace':trace,'even':even,'candidates':candidates}
def run():
 rng=random.Random(P['seed']);rows=[];setups=[]
 for rep in range(P['repetitions']):
  clear_cache();t=time.perf_counter_ns();C=catalogue();setups.append((time.perf_counter_ns()-t)/1e6)
  for family in ['integrals','galois']:
   cases=P[family][:];rng.shuffle(cases)
   for case in cases:
    methods=P['methods'][family][:];rng.shuffle(methods)
    for method in methods:
     clear_cache();t=time.perf_counter_ns()
     if family=='integrals':res=integral(s.sympify(case['expr'],locals={'x':x}),method)
     else:res=radical(s.Poly.from_list(case['coeffs'],x),method,C if method!='direct' else None)
     ms=(time.perf_counter_ns()-t)/1e6;rows.append({'family':family,'id':case['id'],'method':method,'rep':rep,'ms':ms,**res})
  print('rep',rep,'completed',len(rows),flush=True)
 summary={}
 for family in P['methods']:
  summary[family]={}
  for method in P['methods'][family]:
   rs=[r for r in rows if r['family']==family and r['method']==method];med={c['id']:statistics.median(r['ms'] for r in rs if r['id']==c['id']) for c in P[family]}
   summary[family][method]={'sum_case_medians_ms':sum(med.values()),'medians':med,'first_run_paths':{p:sum(r['rep']==0 and r['path']==p for r in rs) for p in sorted({r['path'] for r in rs})},'first_run_prime_tests':sum(len(r.get('trace',[])) for r in rs if r['rep']==0)}
 data={'environment':{'python':sys.version,'sympy':s.__version__,'platform':platform.platform()},'catalogue_setup_ms':setups,'catalogue':C,'rows':rows,'summary':summary}
 pathlib.Path('results.json').write_text(json.dumps(data,indent=2)+'\n');print(json.dumps({fam:{m:{k:v for k,v in d.items() if k!='medians'} for m,d in meth.items()} for fam,meth in summary.items()},indent=2));print('catalogue',setups)
if __name__=='__main__':run()
