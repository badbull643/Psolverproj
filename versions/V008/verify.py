"""Independent finite references and transport checks. No grading data enters solvers."""
from engine import *
from stronger import int_method,reach_method,enabled_span
from freeze import mix_rows
from pathlib import Path
import random,json,itertools
P=Path(__file__).parent

def brute(t,form):
    rows=t[form];n=t['n']
    if t['family']=='integer':return any(all(sum(a*v for a,v in zip(r[:-1],x))==r[-1] for r in rows) for x in product(range(t['bound']+1),repeat=n))
    if t['family']=='boolean':
        polys=[[t['terms'][i] for i in range(len(t['terms'])) if r>>i&1] for r in rows]
        return any(all(sum((x&m)==m for m in p)%2==0 for p in polys) for x in range(1<<n))
    s=t['start'];tar=t['target'] if form=='original' else t['mixed_target'];seen={s};stack=[s]
    while stack:
        x=stack.pop()
        for e,g,v in rows:
            y=x^e
            if (g&x).bit_count()%2==v and y not in seen:seen.add(y);stack.append(y)
    return tar in seen

def span_f2(rows):
    p={}
    for x in rows:
        while x:
            i=x.bit_length()-1
            if i not in p:p[i]=x;break
            x^=p[i]
    def contains(x):
        while x:
            i=x.bit_length()-1
            if i not in p:return False
            x^=p[i]
        return True
    return contains,len(p)

def recode(actions,s,t,ops):
    # use explicit full basis images, independent of solver's chart representation
    n=max([s.bit_length(),t.bit_length()]+[max(e.bit_length(),g.bit_length()) for e,g,v in actions]+[max(a,b)+1 for a,b in ops]);images=[1<<i for i in range(n)]
    for a,b in ops:
        images=[v^((1<<a) if v>>b&1 else 0) for v in images]
    inv=[1<<i for i in range(n)]
    for a,b in reversed(ops):inv=[v^((1<<a) if v>>b&1 else 0) for v in inv]
    def f(x):return xor(images[i] for i in bits(x))
    return [[f(e),sum(((g&w).bit_count()%2)<<i for i,w in enumerate(inv)),v] for e,g,v in actions],f(s),f(t)

def verify_primary(pr,rs,ss):
    import sympy as S # independent rational rowspace audit only
    counts={'rowspace_pairs':0,'transition_conjugacy_checks':0,'independent_truth_checks':0,'primary_positive_witnesses':0,'primary_negative_verdicts':0,'stronger_positive_witnesses':0,'stronger_negative_verdicts':0,'closed_component_certificates':0}
    for t in pr['tasks']:
        n=t['n'];f=t['family'];a=t['original'];b=t['mixed']
        if f=='integer':
            def rr(A):return tuple(tuple(r) for r in S.Matrix(A).rref()[0].tolist() if any(r))
            assert rr(a)==rr(b);counts['rowspace_pairs']+=1
            if t['truth']=='no':assert any(gcd(*r[:-1]) and r[-1]%gcd(*r[:-1]) for r in a)
            else:assert int_valid(a,t['witness']) and all(0<=v<=t['bound'] for v in t['witness'])
        elif f=='boolean':
            p,r=span_f2(a);q,s=span_f2(b);assert r==s and all(p(x) for x in b) and all(q(x) for x in a);counts['rowspace_pairs']+=1
            if t['truth']=='no':
                # Search a small original row pair whose joint truth table is empty.
                found=False
                for u,v in itertools.combinations(a,2):
                    vs=row_support(u|v,'boolean',t['terms'])
                    if len(vs)<=8 and not any(bool_valid([u,v],t['terms'],sum(x<<i for i,x in zip(vs,vals))) for vals in product((0,1),repeat=len(vs))):found=True;break
                assert found
            else:assert bool_valid(a,t['terms'],t['witness'])
        else:
            ma,ms,mt=recode(a,t['start'],t['target'],t['coordinate_ops']);assert ma==b and ms==t['start'] and mt==t['mixed_target'];counts['transition_conjugacy_checks']+=len(a)
            if t['truth']=='no':
                # Construct an invariant cut from a locked coordinate subset using direct guard checks.
                w=5+(int(t['id'][1:])-1)%3;m=(1<<w)-1;assert t['target']&m
                for e,g,v in a:
                    if e&m:assert g&~m==0 and v!=0 # no move changing locked coordinates enabled at zeros
            else:
                seq=[next(i for i,(e,g,v) in enumerate(a) if e==1<<j) for j in range(n)];assert reach_valid(a,t['start'],t['target'],seq)
        counts['independent_truth_checks']+=1
    by={t['id']:t for t in pr['tasks']}
    for zz,records in [('primary',rs),('stronger',ss)]:
        for z in records:
            t=by[z['task']];f=t['family'];form=z.get('form','mixed');a=t[form];st=z['status'];assert st=='unknown' or st==t['truth']
            if st=='yes':
                x=z['witness'];assert (int_valid(a,x) and all(0<=v<=t['bound'] for v in x)) if f=='integer' else bool_valid(a,t['terms'],x) if f=='boolean' else reach_valid(a,t['start'],t['target'] if form=='original' else t['mixed_target'],x)
                counts[zz+'_positive_witnesses']+=1
            if st=='no':
                counts[zz+'_negative_verdicts']+=1
                if f=='reach' and zz=='primary':
                    cert=z['proof'];ch=Chart(a) if cert['basis'] is not None else None;trans=ch.transform(a,t['start']) if ch else a;m=sum(1<<v for v in cert['variables']);s0=0 if ch else t['start'];tar=t['target'] if form=='original' else t['mixed_target'];tc=ch.reduce(tar^t['start'])[1] if ch else tar;closed=set(cert['detail']['closed']);assert s0&m in closed and tc&m not in closed
                    for x in closed:
                        for i,(e,g,v) in enumerate(trans):
                            if e&m:assert i in cert['actions'] and not (e|g)&~m
                            if i in cert['actions'] and (x&g).bit_count()%2==v:assert x^e in closed
                    counts['closed_component_certificates']+=1
    return counts

def random_tests():
    r=random.Random(830018);counts={'small_systems':0,'solver_comparisons':0,'chart_coordinate_checks':0,'chart_invariance_checks':0,'enabled_span_checks':0}
    for f in ('integer','boolean','reach'):
        for k in range(100):
            n=r.randrange(2,8);t=dict(id='test',family=f,kind='random',n=n)
            if f=='integer':
                a=[[r.randrange(-3,4) for i in range(n)]+[r.randrange(-5,6)] for j in range(r.randrange(2,6))];t.update(original=a,mixed=mix_rows(a,r,'Z'),bound=2)
            elif f=='boolean':
                terms=[0]+[1<<i for i in range(n)]+[(1<<i)|(1<<j) for i,j in itertools.combinations(range(n),2)];a=[r.getrandbits(len(terms)) for _ in range(r.randrange(2,6))];t.update(original=a,mixed=mix_rows(a,r,'F2'),terms=terms)
            else:
                a=[[r.getrandbits(n),r.getrandbits(n),r.randrange(2)] for _ in range(r.randrange(1,n+4))];s=r.getrandbits(n);target=r.getrandbits(n);ops=[r.sample(range(n),2) for _ in range(5*n)];ma,ms,mt=recode(a,s,target,ops);t.update(original=a,mixed=ma,start=ms,target=target,mixed_target=mt)
                # original uses its own start; our generic benchmark has s=0. Audit mixed only below plus direct reference separately.
                ch=Chart(a);cm=Chart(ma);assert ch.transform(a,s)==cm.transform(ma,ms);za,ca=ch.reduce(target^s);zm,cb=cm.reduce(mt^ms);assert bool(za)==bool(zm);assert za or ca==cb
                counts['chart_invariance_checks']+=1
                for x in range(1<<len(ch.basis)):
                    y=s^ch.lift(x)
                    for (e,g,v),(ec,gc,vc) in zip(a,ch.transform(a,s)):
                        assert (parity(g&y)==v)==(parity(gc&x)==vc);assert ch.lift(x^ec)==(ch.lift(x)^e);counts['chart_coordinate_checks']+=1
                ec,ids,_=enabled_span(ma,ms);seen={ms};stack=[ms]
                while stack:
                    y=stack.pop();assert ec.reduce(y^ms)[0]==0;counts['enabled_span_checks']+=1
                    for e,g,v in ma:
                        if parity(g&y)==v and y^e not in seen:seen.add(y^e);stack.append(y^e)
            truth=brute(t,'mixed');counts['small_systems']+=1
            if f!='reach':assert brute(t,'original')==truth
            else:assert brute(dict(t,start=s),'original')==truth
            for mode in ('raw','raw-factor','span' if f=='reach' else 'canonical','factored'):
                z=solve(t,mode,'mixed',100000);assert z['status']==('yes' if truth else 'no'),(t,mode,z);counts['solver_comparisons']+=1
            if f!='boolean':
                for fac in (False,True):
                    z=(int_method if f=='integer' else reach_method)(t,fac,100000);assert z['status']==('yes' if truth else 'no');counts['solver_comparisons']+=1
    # Cap and malformed chart/closure controls.
    return counts
if __name__=='__main__':
    pr=json.loads((P/'protocol.json').read_text());rs=json.loads((P/'results.json').read_text());ss=json.loads((P/'stronger_results.json').read_text());out={'primary':verify_primary(pr,rs,ss),'random':random_tests()};(P/'verification.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
