"""Independent evidence and finite obligation audit, then fixed trajectory reruns."""
import json
from collections import Counter
from v171_experiment import *
from psolve import projection as P
def load(k):return json.loads((ROOT/(k+'.json')).read_text())
def audit(z):
    f,n,r,cap,arm=(z[k] for k in ('family','n','rep','cap','arm'))
    _,es,*_=data(f,n,r)
    assert list(es)==z['edges'] and D.binding(n,es)==z['binding']
    assert E.verify(n,es,z['certificate'])==z['verified'] and z['paid']<=cap
    counts=Counter()
    if z['component']:
        comp=z['component'];masks=[sum(1<<v for v in vs) for vs in comp['blocks']]
        assert sorted(v for vs in comp['blocks'] for v in vs)==list(range(n))
        assert all(sum(e&m==e for m in masks)==1 for e in es)
        if comp['status']=='closed':
            assert z['verified']['exact'] and z['verified']['lower']==comp['lower']==comp['upper']
            assert len(set(comp['pattern_refs']))==comp['unique_patterns']
            assert comp['actual_work']<=comp['work_bound']
            counts['closed']+=1
    verifier=D.Verifier()
    for fr in z['obligations']:
        g=fr['goals'];lo,hi=g['interval'];assert g['required']==([[0,lo+1],[1,hi-1]] if lo<hi else [])
        assert fr['target']==min(hi,fr['context']['provisional_upper'])-1
        for i,p in fr['plans'].items():
            den=p['denominator'];rows=p['blocks'];B.coverage(n,den,tuple((tuple(b['vertices']),b['weight']) for b in rows),D.MAX_LOCAL)
            lower=upper=0;missing={}
            for b in rows:
                vs=b['vertices'];k=len(vs);ce=B.induced(vs,es)
                assert list(ce)==b['edges'] and b['key']==D.identity(k,ce)
                if 'ref' in b:
                    a=u=verifier.check(b['ref'],z['certificate']['nodes'])
                    node=z['certificate']['nodes'][b['ref']]
                    assert node['size']==k and node['edges']==list(ce)
                else:
                    a=E.witness_certificate(k,ce,b['witness'])['lower']
                    used=0
                    for e in b['pack']:
                        assert e in ce and not used&e;used|=e
                    u=k-len(b['pack']);missing[b['key']]=k
                assert (a,u)==(b['lower'],b['upper'])
                lower+=b['weight']*a;upper+=b['weight']*u
            assert (lower//den,upper//den)==(p['lower'],p['upper'])
            assert p['entries']==sum(1<<k for k in missing.values() if k<=B.BLOCK_CAP)
            assert p['work']==2*p['entries'] and p['target']==fr['target']
            if p['status']=='excluded':assert p['lower']>p['target']
            if p['status']=='guaranteed':
                assert p['upper']<=p['target'] and p['exact_workers'] and p['affordable'] and p['work']<=fr['remaining']
                assert all(k<=B.BLOCK_CAP for k in missing.values())
            counts[p['status']]+=1
        if fr['route']=='guaranteed':
            expected=min((p['work'],p['upper'],int(i)) for i,p in fr['plans'].items() if p['status']=='guaranteed')
            assert fr['chosen']==expected[-1]
        if fr['route']=='fallback':
            p=fr['plans'].get(str(fr['chosen']));assert p is None or p['status']!='excluded'
    # A guaranteed executed acquisition must actually meet its planned ceiling.
    outcomes=[e for e in z['stats']['events'] if e['event']=='cover_outcome']
    chosen=[fr for fr in z['obligations'] if fr['chosen']>=0]
    if arm=='V171':
        assert len(outcomes)==len(chosen)
        for fr,e in zip(chosen,outcomes):
            if fr['route']=='guaranteed':
                p=fr['plans'][str(fr['chosen'])]
                assert e['actual']<=p['target'] and e['measured_cost']<=p['work']
    return counts
def main():
    counts=Counter();runs=0;reruns=0
    for f,n,r,cap in cases():
        for arm in PROTOCOL['arms']+(['V163'] if cap==192000 else []):
            z=load(label(f,n,r,cap,arm));counts.update(audit(z));runs+=1
            if cap==192000 and r==0 and arm in PROTOCOL['arms']:
                w=run(f,n,r,cap,arm)
                for k in ['certificate','paid','verified','component','obligations','meta']:
                    assert json.loads(json.dumps(w[k]))==z[k],(k,f,n,arm)
                reruns+=1
    result=dict(certificates=runs,trajectory_reruns=reruns,obligations=dict(counts))
    save('replay_summary',result);print(result,flush=True)
if __name__=='__main__':main()
