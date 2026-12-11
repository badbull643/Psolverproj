"""Independent exact certificate verifier; does not import experiment.py or scipy."""
import itertools,math,json,collections
from fractions import Fraction as Q
from pathlib import Path
p=Path(__file__).parent; P=json.loads((p/'protocol.json').read_text()); R=json.loads((p/'results/raw.json').read_text()); menu=P['menu']
counts=collections.Counter(); unresolved=[]
def embed(v,law):
    if law=='quadratic':return [1]+list(v)+[v[i]*v[j] for i,j in itertools.combinations_with_replacement(range(len(v)),2)]
    return [1]+list(v)
def dot(x,y):return sum(a*b for a,b in zip(x,y))
def verify(A,b,law,res,history):
    counts['checked_law_records']+=1
    pmod=int(law[3:]) if law.startswith('mod') else None
    def zero(x):return x%pmod==0 if pmod else x==0
    a=[embed(x,law) for x in A]; t=embed(b,law)
    status=res['status']; assert status in ('blocked','exclude')
    if 'via' in res:
        w=list(map(Q,history[res['via']]['weights'])); assert len(w)==len(A) and sum(w)==1
        assert all(sum(wj*aj[i] for wj,aj in zip(w,A))==b[i] for i in range(len(b)))
        if law=='halfspace': assert min(w)>=0
        else: assert pmod and all(math.gcd(wj.denominator,pmod)==1 for wj in w)
        counts['skips']+=1; return
    if status=='blocked':
        w=list(map(Q,res['weights']));assert len(w)==len(A)
        if pmod: assert all(x.denominator==1 for x in w)
        if law=='halfspace': assert min(w)>=0
        for i in range(len(t)): assert zero(sum(wj*aj[i] for wj,aj in zip(w,a))-t[i])
        counts['obstructions']+=1
    else:
        c=list(map(Q,res['dual']));assert len(c)==len(t)
        if pmod:assert all(x.denominator==1 for x in c)
        if law=='halfspace':assert all(dot(c,aj)>=0 for aj in a) and dot(c,t)<0
        else:assert all(zero(dot(c,aj)) for aj in a) and not zero(dot(c,t))
        counts['separators']+=1
for ca,re in zip(P['cases'],R):
    assert ca['id']==re['id'] and len(ca['B'])==len(re['queries']) and len(ca['A'])==re['nA']; A=ca['A']; coverage={x:set() for x in menu}
    for i,(b,q) in enumerate(zip(ca['B'],re['queries'])):
        assert q['b']==b and q['overlap']==(b in A)
        for mode in ('eager','fixed','guided'):
            h=q[mode]['laws']; assert list(h)==menu[:len(h)]
            for law,r in h.items():
                verify(A,b,law,r,h)
                if mode=='eager' and r['status']=='exclude':coverage[law].add(i)
                assert r['status']==q['eager']['laws'][law]['status']
            first=next((law for law,r in h.items() if r['status']=='exclude'),None); assert q[mode]['first']==first
            assert q[mode]['calls']==sum('via' not in r for r in h.values())
            if mode=='eager': assert len(h)==len(menu)
            elif first: assert list(h)[-1]==first
            else:assert len(h)==len(menu)
        assert q['fixed']['first']==q['guided']['first']==q['eager']['first']
        if q['overlap']:assert q['guided']['first'] is None
        if 'extension' in q:
            d=q['extension']['denominator_gcd']; h=q['guided']['laws']; ds=[]
            for law in ('affine','halfspace'):
                if 'weights' in h.get(law,{}):ds.append(math.lcm(*(Q(x).denominator for x in h[law]['weights'])))
            assert d==math.gcd(*ds) if ds else d==0
            required={f'mod{n}' for n in range(5,32) if d and d%n==0 and all(n%k for k in range(2,n))}
            assert set(q['extension']['tests'])==required
            for law,r in q['extension']['tests'].items():verify(A,b,law,r,{})
            if not any(r['status']=='exclude' for r in q['extension']['tests'].values()):unresolved.append(dict(case=ca['id'],b=b,overlap=q['overlap'],denominator_gcd=d))
        if 'direct_gcd' in q:
            g=0
            for a in A:g=math.gcd(g,abs(a[0]-A[0][0]))
            assert q['direct_gcd']['gcd']==g
            assert q['direct_gcd']['residue']==((b[0]-A[0][0])%g if g else None)
            counts['gcd_checks']+=1
        counts['query_checks']+=1
    possible=set().union(*coverage.values()); sols=[];best=len(menu)+1
    for mask in range(1<<len(menu)):
        selected=[l for j,l in enumerate(menu) if mask>>j&1]
        if set().union(*(coverage[l] for l in selected))==possible:
            if len(selected)<best:best=len(selected);sols=[]
            if len(selected)==best:sols.append(tuple(selected))
    assert set(sols)==set(map(tuple,re['min_covers']));counts['min_cover_checks']+=1
out=dict(counts=counts,unresolved=unresolved)
(p/'results/audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
