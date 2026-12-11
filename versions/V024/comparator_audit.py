import json,sympy as s,time
from pathlib import Path
x,y=s.symbols('x y');start=time.perf_counter()
P=json.loads(Path('protocol.json').read_text());refs=json.loads(Path('reference.json').read_text());rs=json.loads(Path('comparator_results.json').read_text());main=json.loads(Path('results.json').read_text());follow={z['id']:z['result'] for z in json.loads(Path('followup_results.json').read_text())}
def p(t):return s.sympify(t,locals={'x':x,'y':y})
def sub(f,T):return s.Poly(f.xreplace({x:T[0],y:T[1]}),x,y,domain=s.QQ).as_expr()
def same(a,b):assert s.Poly(a-b,x,y,domain=s.QQ).is_zero
def sign(f,sg):
    if f==0:return
    F=s.Poly(sg*f,x,y,domain=s.QQ)
    if len(f.free_symbols)<=1:
        z=next(iter(f.free_symbols),x);P=s.Poly(sg*f,z,domain=s.QQ);assert P.LC()>0 and P.degree()%2==0
        for ff,m in P.sqf_list()[1]:
            if m%2:assert ff.count_roots(-s.oo,s.oo)==0
    else:assert all(v>0 and all(i%2==0 for i in a) for a,v in F.terms())
def order(h,sg,domain):
    d=s.diff(h,x);assert d!=0
    if not domain:sign(d,sg)
    else:
        try:sign(d,sg)
        except AssertionError:assert all(c>0 for c in s.Poly(sg*d.subs(x,domain*x),x).coeffs())
count=0;bg=0
for c,z,r in zip(P['cases'],rs,main):
    assert z['id']==c['id']==r['id'];T=tuple(map(p,c['T']));q=p(c['q']);k=c['lag'];powers=[q]
    for _ in range(max(2,k)):powers.append(sub(powers[-1],T))
    g=s.expand(powers[k]-q) if k else None;a=z['result'];domain=None
    if a['status']=='proved':
        assert refs[c['id']]['truth']!='false';law=a['law'];count+=1
        if a.get('range'):
            t=a['range'];domain=t['sign'];same(p(t['polynomial']),powers[t['steps']]);sign(p(t['polynomial']),domain)
        if law=='identity':same(g,0)
        elif law=='signed_gap':sign(g,a['sign'])
        elif law=='invariant_increment':same(g,p(a['g']));same(sub(g,T),g)
        elif law=='invariant_ratio':
            R=p(a['r']);same(powers[1],R*q);same(sub(R,T),R)
            if k%2:sign(R,1)
        elif law=='scalar_order_on_image':
            h=p(a['h']);same(powers[a['steps']+1],h.subs(x,powers[a['steps']]))
            if h.has(x):order(h,a['sign'],domain);assert a['sign']==1 or k%2==0
        elif law=='product_on_range':
            h=p(a['h']);same(T[0],y);assert q==x and k%3==0;same(T[1],p(a['c'])+p(a['scale'])*h*h.subs(x,y));order(h,a['sign'],domain)
        else:
            assert law in ('constant_drift','square_gap','squarefree_gap');v=p(a['potential']);same(sub(v,T)-v,p(a['target']))
            if law=='constant_drift':same(p(a['target']),1)
            else:
                b=p(a['base']);same(p(a['target']),b*b)
                if law=='square_gap':same(b,g)
                else:assert s.Poly(b,x,y).monic().sqf_part()==s.Poly(g,x,y).monic().sqf_part()
    # Bregman transport identity, independently verify every selected ordered pairing.
    a=r['results']['discovery'].get('selected',{});cands=[]
    if a.get('law')=='ordered_pairing':cands.append(a)
    a=follow.get(c['id'],{})
    if a.get('law')=='ordered_pairing_extended' and a.get('status')=='proved':cands.append(a)
    for a in cands:
        h=p(a['h'])*a['sign'];V=p(a['potential'])*a['sign'];H=s.integrate(h,x)
        # Instead of expanding W∘T (potentially very expensive), verify telescoping via the known orbit substitutions.
        W=sum(H.subs(x,powers[j]) for j in range(k))-V
        Wnext=sum(H.subs(x,powers[j+1]) for j in range(k))-sub(V,T)
        breg=H.subs(x,powers[k])-H.subs(x,q)-h.subs(x,q)*g
        same(Wnext-W,breg);bg+=1
out={'comparator_proofs':count,'Bregman_transports':bg,'elapsed_seconds':time.perf_counter()-start}
Path('comparator_audit_results.json').write_text(json.dumps(out,indent=2)+'\n');print(out)
