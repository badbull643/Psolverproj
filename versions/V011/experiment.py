import sympy as s, json, time, itertools, sys, signal, platform
from pathlib import Path
x,y=s.symbols('x y'); X=(x,y); cfg=json.load(open('protocol.json')); C=cfg['caps'];
class Timeout(Exception): pass
def alarm(*args):raise Timeout()
signal.signal(signal.SIGALRM,alarm)
def poly(e):return s.Poly(e,*X,domain=s.QQ)
def monoms(z,d):
 return [s.prod(c**e for c,e in zip(z,exps)) for exps in itertools.product(range(d+1),repeat=len(z)) if sum(exps)<=d]
def sub(f,z,h):return f.subs(dict(zip(z,h)),simultaneous=True).expand()
def metrics(p):
 return max([max(abs(int(c.p)).bit_length(),int(c.q).bit_length()) for c in poly(p).coeffs()] or [0])
def certify(A,B,z,h,t):
 aa=poly(sub(A,z,h)); bb=poly(sub(B,z,h)); tt=poly(t)
 if aa.is_zero or not (aa*tt-bb).is_zero:return None
 if aa.total_degree()==0: return dict(A=str(A),B=str(B),fallback=None,global_=True)
 for f in [s.Integer(0),s.Integer(1),*z]:
  delta=tt-poly(sub(f,z,h));
  for m in (1,2):
   quotient,remainder=(delta**m).div(aa)
   if remainder.is_zero:return dict(A=str(A),B=str(B),fallback=str(f),power=m,quotient=str(quotient.as_expr()),global_=True)
 return dict(A=str(A),B=str(B),fallback=None,global_=False)
def covers(branches,z,h):
 if any(b['global_'] for b in branches):return True
 den=[sub(s.sympify(b['A']),z,h) for b in branches]
 if len(den)<2:return False
 return s.groebner(den,*X,domain=s.QQ).contains(s.Integer(1))
def relation_matrix(h,t,z,stats):
 m=monoms(z,C['max_candidate_degree']); images=[poly(sub(v,z,h)) for v in m]; tt=poly(t)
 def cols_to_matrix(cols):
  support=sorted(set().union(*(set(c.monoms()) for c in cols))); stats['matrix_cells']+=len(support)*len(cols);stats['max_rows']=max(stats['max_rows'],len(support));stats['max_columns']=max(stats['max_columns'],len(cols));
  stats['max_coeff_bits']=max(stats['max_coeff_bits'],max([max(abs(int(v.p)).bit_length(),int(v.q).bit_length()) for c in cols for v in c.coeffs()] or [0]));return s.Matrix([[c.coeff_monomial(a) for c in cols] for a in support])
 mat=cols_to_matrix(images+[tt]); ns=mat.nullspace();stats['linear_systems']+=1
 for v in ns:
  if v[-1]!=0:yield s.Integer(1),s.expand(sum(-c/v[-1]*p for c,p in zip(v[:-1],m)));return
 mat=cols_to_matrix([v*tt for v in images]+[-v for v in images]); ns=mat.nullspace();stats['linear_systems']+=1
 for v in ns:
  A=s.expand(sum(c*p for c,p in zip(v[:len(m)],m)));B=s.expand(sum(c*p for c,p in zip(v[len(m):],m)))
  if A!=0:yield A,B
def relation_groebner(h,t,z,stats):
 w=s.Symbol('w'); g=s.groebner([v-p for v,p in zip(z,h)]+[w-t],*X,w,*z,order='lex',domain=s.QQ);stats['groebner_calls']+=1;stats['basis_terms']+=sum(len(p.terms()) for p in g.polys)
 wred=g.reduce(w)[1];
 if not wred.has(x,y,w):yield s.Integer(1),wred;return
 for p in g.polys:
  f=p.as_expr()
  if f.has(x,y) or not f.has(w):continue
  pol=s.Poly(f,w)
  if pol.degree()==1:yield pol.nth(1),-pol.nth(0)
def solve(case,method):
 start=time.perf_counter(); stats={'matrix_cells':0,'max_rows':0,'max_columns':0,'max_coeff_bits':0,'linear_systems':0,'groebner_calls':0,'basis_terms':0,'candidates':0,'cover_checks':0,'pullbacks':0,'max_iterate_degree':0,'max_iterate_terms':0,'max_iterate_coeff_bits':0}; history=[]; status='delay_cap'; result=None
 signal.setitimer(signal.ITIMER_REAL,C['wall_seconds_per_method_case'])
 try:
  T=list(map(s.sympify,case['T'])); q=s.sympify(case['q']); h=[q];
  for k in range(1,C['max_delay']+1):
   t=sub(h[-1],X,T); stats['pullbacks']+=1; p=poly(t); stats['max_iterate_degree']=max(stats['max_iterate_degree'],p.total_degree());stats['max_iterate_terms']=max(stats['max_iterate_terms'],len(p.terms()));stats['max_iterate_coeff_bits']=max(stats['max_iterate_coeff_bits'],metrics(t));
   if p.total_degree()>C['max_iterate_degree'] or len(p.terms())>C['max_iterate_terms']:status='iterate_cap';break
   z=s.symbols('z0:'+str(k)); branches=[]; hist=dict(k=k,degree=p.total_degree(),terms=len(p.terms()),accepted_relations=[]);history.append(hist)
   source=relation_matrix if method=='selective' else relation_groebner
   for A,B in itertools.islice(source(h,t,z,stats),C['max_candidates_per_delay']):
    stats['candidates']+=1; branch=certify(A,B,z,h,t)
    if branch is None:continue
    branches.append(branch);hist['accepted_relations'].append(branch);stats['cover_checks']+=1
    if covers(branches,z,h):
     status='global';result={'k':k,'h':list(map(str,h)),'target':str(t),'branches':branches};break
   if result:break
   h.append(t)
 except Timeout:status='wall_cap'
 finally:signal.setitimer(signal.ITIMER_REAL,0)
 return dict(id=case['id'],method=method,status=status,seconds=time.perf_counter()-start,stats=stats,history=history,result=result)
if __name__=='__main__':
 allr=[]
 for rep in range(int(sys.argv[1]) if len(sys.argv)>1 else 1):
  for case in cfg['cases']:
   for method in (['selective','elimination'] if rep%2==0 else ['elimination','selective']):
    r=solve(case,method);r['repeat']=rep;allr.append(r);print(rep,case['id'],method,r['status'],r['result']['k'] if r['result'] else '-',round(r['seconds']*1000,2),flush=True)
  Path('results.json').write_text(json.dumps(allr,indent=2)+'\n')
 Path('environment.json').write_text(json.dumps({'python':sys.version,'sympy':s.__version__,'platform':platform.platform()},indent=2)+'\n')
