import itertools as it, json, math,time, collections
from fractions import Fraction as F
from pathlib import Path
from scipy.optimize import linprog
import numpy as np
root=Path(__file__).parent
P=json.loads((root/'protocol.json').read_text()); menu=P['menu']

def linear(A,b,p=None):
    # Columns are feature vectors. Row operations retain dual certificate.
    m=len(b); n=len(A)
    def norm(x): return x%p if p else F(x)
    rows=[[norm(x) for x in [*(a[i] for a in A),b[i],*(int(i==j) for j in range(m))]] for i in range(m)]
    piv=[]; r=0
    for j in range(n):
        k=next((k for k in range(r,m) if rows[k][j]),None)
        if k is None: continue
        rows[r],rows[k]=rows[k],rows[r]
        inv=pow(rows[r][j],-1,p) if p else 1/rows[r][j]
        rows[r]=[norm(x*inv) for x in rows[r]]
        for k in range(m):
            if k!=r and rows[k][j]:
                q=rows[k][j]; rows[k]=[norm(a-q*b) for a,b in zip(rows[k],rows[r])]
        piv.append(j);r+=1
        if r==m: break
    for k in range(r,m):
        if rows[k][n]:
            return dict(status='exclude',dual=[str(x) for x in rows[k][n+1:]])
    w=[norm(0)]*n
    for i,j in enumerate(piv):w[j]=rows[i][n]
    return dict(status='blocked',weights=[str(x) for x in w])

def features(x,quad=False):
    return (1,*x,*(x[i]*x[j] for i in range(len(x)) for j in range(i,len(x)))) if quad else (1,*x)

def hull(A,b):
    # Primal convex weights, then dual affine functional. Every returned certificate exact.
    av=np.array([features(a) for a in A],float); bv=np.array(features(b),float)
    r=linprog(np.zeros(len(A)),A_eq=av.T,b_eq=bv,bounds=(0,None),method='highs')
    if r.success:
        w=[F(float(x)).limit_denominator(10**6) for x in r.x]
        if min(w)>=0 and all(sum(wi*a[j] for wi,a in zip(w,map(features,A)))==bj for j,bj in enumerate(features(b))):
            return dict(status='blocked',weights=list(map(str,w)))
    r=linprog(np.zeros(len(bv)), A_ub=-av,b_ub=np.zeros(len(A)),A_eq=[bv],b_eq=[-1],bounds=[(None,None)]*len(bv),method='highs')
    if r.success:
        c=[F(float(x)).limit_denominator(10**6) for x in r.x]
        dot=lambda a:sum(ci*ai for ci,ai in zip(c,features(a)))
        if all(dot(a)>=0 for a in A) and dot(b)<0: return dict(status='exclude',dual=list(map(str,c)))
    return dict(status='unknown')

def test(A,b,law):
    if law=='halfspace':return hull(A,b)
    p=int(law[3:]) if law.startswith('mod') else None
    quad=law=='quadratic'
    return linear([features(a,quad) for a in A],features(b,quad),p)

def denom(r):return math.lcm(*(F(x).denominator for x in r['weights']))
def blocked_via(law,history):
    for prev in ('affine','halfspace'):
        r=history.get(prev,{})
        if r.get('status')!='blocked' or 'weights' not in r: continue
        if law=='halfspace' and all(F(x)>=0 for x in r['weights']): return prev
        if law.startswith('mod') and math.gcd(denom(r),int(law[3:]))==1:return prev
    return None

def route(A,b,kind):
    history={}; calls=0; t=time.perf_counter_ns()
    for law in menu:
        why=blocked_via(law,history) if kind=='guided' else None
        if why: history[law]=dict(status='blocked',via=why)
        else: history[law]=test(A,b,law); calls+=1
        if kind!='eager' and history[law]['status']=='exclude':break
    return dict(laws=history,calls=calls,ms=(time.perf_counter_ns()-t)/1e6,first=next((law for law,r in history.items() if r['status']=='exclude'),None))

def primes(d):
    return [p for p in range(2,32) if d%p==0 and all(p%q for q in range(2,math.isqrt(p)+1))]

out=[]
for ca in P['cases']:
    A=ca['A']; case=dict(id=ca['id'],nA=len(A),queries=[])
    for b in ca['B']:
        r={'b':b,'overlap':b in A}
        for kind in ('eager','fixed','guided'):r[kind]=route(A,b,kind)
        assert r['fixed']['first']==r['guided']['first']
        h=r['guided']['laws']; t=time.perf_counter_ns()
        if r['guided']['first'] is None:
            ds=[denom(h[x]) for x in ('affine','halfspace') if x in h and h[x]['status']=='blocked' and 'weights' in h[x]]
            d=math.gcd(*ds) if ds else 0
            new={f'mod{p}':test(A,b,f'mod{p}') for p in primes(d) if p not in (2,3)} if d else {}
            r['extension']=dict(denominator_gcd=d,tests=new,ms=(time.perf_counter_ns()-t)/1e6)
        if len(b)==1:
            gcd=math.gcd(*(a[0]-A[0][0] for a in A)); r['direct_gcd']=dict(gcd=gcd,residue=(b[0]-A[0][0])%gcd if gcd else None)
        case['queries'].append(r)
    cover={law:{i for i,q in enumerate(case['queries']) if q['eager']['laws'][law]['status']=='exclude'} for law in menu}
    possible=set().union(*cover.values()); case['min_covers']=[list(c) for k in range(len(menu)+1) for c in it.combinations(menu,k) if set().union(*(cover[x] for x in c))==possible and not any(set().union(*(cover[x] for x in cc))==possible for cc in it.combinations(menu,k-1))] if possible else [[]]
    out.append(case); print(ca['id'],len(A),len(ca['B']),len(possible),case['min_covers'],flush=True)
(root/'results'/'raw.json').write_text(json.dumps(out,indent=2)+'\n')
qs=[q for c in out for q in c['queries']]
summary={'cases':len(out),'queries':len(qs),'overlaps':sum(q['overlap'] for q in qs),'fixed_success':sum(q['fixed']['first'] is not None for q in qs),'extension_success':sum(any(r['status']=='exclude' for r in q.get('extension',{}).get('tests',{}).values()) for q in qs),'calls':{k:sum(q[k]['calls'] for q in qs) for k in ('eager','fixed','guided')},'ms':{k:sum(q[k]['ms'] for q in qs) for k in ('eager','fixed','guided')},'first':dict(collections.Counter(q['guided']['first'] or 'unresolved' for q in qs)),'skips':dict(collections.Counter(law for q in qs for law,r in q['guided']['laws'].items() if 'via' in r)), 'extension_ms':sum(q.get('extension',{}).get('ms',0) for q in qs),'extension_tests':sum(len(q.get('extension',{}).get('tests',{})) for q in qs)}
(root/'results'/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
