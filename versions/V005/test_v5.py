"""Offline tests for symbolic, grammar, reverse-row and adapter semantics."""
import json,random,sys,types,math
from pathlib import Path
from engine import *
from v5 import protocol,run_one,validate_saved,normalize,Toy,Local,backend_check,prompt,ROOT
from v4_reference import State,direct,verify_witness
from v4_goal_fix import witness_stop,solve

def test():
    rng=random.Random(6401);checks=Counter();pr=protocol();refs={r['task']:r for r in json.loads((ROOT/'references.json').read_text())}
    # Independent concrete truth table test of substitution and exact reverse rows on random small maps.
    for case in range(80):
        n=rng.randrange(3,6);degree=rng.randrange(1,n+1)
        rules=[]
        for _ in range(3):rules.append({str(i):rng.sample(range(1<<n),rng.randrange(1,5)) for i in rng.sample(range(n),rng.randrange(1,n+1))})
        t=dict(n=n,degree=degree,rules=rules,start=rng.randrange(1<<n),target=rng.randrange(1<<n),id='test')
        st=Engine(t);D=list(dictionary(t));F=maps(t)
        for m in D:
            s=st.signature(m)
            for j in range(len(rules)):
                terms={q for jj,q in s if jj==j}
                for x in range(1<<n):
                    assert val(terms,x)==(val([m],apply(t,x,j))^val([m],x));checks['concrete_residual_evaluations']+=1
        for j in range(len(rules)):
            for q in range(1<<n):
                actual,_,_=reverse_features(t,F,j,q)
                expected={m for m in D if (j,q) in st.signature(m)}
                assert actual==expected;checks['reverse_rows_exact']+=1
        rng.shuffle(D)
        for m in D:
            e=st.add(m)
            if e['kind'] in ('lemma','separator'):
                p=e['relation'];assert verify(t,p,e['kind']=='separator')
                for j in range(len(rules)):
                    for x in range(1<<n):assert val(p,x)==val(p,apply(t,x,j));checks['concrete_invariant_evaluations']+=1
            if st.certificate:break
        # Grammar exactness: enumerate all completions after a random subset is retained.
        seen=set(D[:len(D)//2]);bonus={m:rng.randrange(1,5) for m in D[:5]}
        for p in [0]+D:
            k=p.bit_length();cand=[m for m in D if m not in seen and m&((1<<k)-1)==p]
            assert completions(t,p,seen)==len(cand)
            want=set()
            for m in cand:
                if m==p:want.add(n)
                else:want.add(min(i for i in bits(m) if i>=k))
            assert allowed(t,p,seen)==sorted(want)
            exact=sum(.25**m.bit_count()+2*bonus.get(m,0) for m in cand)
            assert abs(prior_mass(t,p,seen,bonus)-exact)<1e-8;checks['grammar_prefixes_exact']+=1
    # Frozen tasks, exact positive certificates and independently replayed reachable controls.
    for t in pr['tasks']:
        ref=refs[t['id']];p=ref['planted_invariant'];control=ref['kind']=='reachable-control'
        assert verify(t,p,not control);checks['frozen_conserved_polynomials']+=1
        if control:
            x=t['start']
            for j in ref['path']:x=apply(t,x,j);checks['control_path_steps']+=1
            assert x==t['target'];assert not verify(t,p,True)
        else:
            st=Engine(t)
            for m in p:st.add(m)
            assert st.certificate and verify(t,st.certificate);checks['planted_separator_recovered']+=1
            # Corrupt single-term and missing-term certificates; only count known false mutations.
            for m in p:
                q=[a for a in p if a!=m]
                if not verify(t,q,True):checks['rejected_missing_term_mutations']+=1
        # Generator transformations are involutions; test on concrete random points, not an exhaustive proof.
        for j in range(len(t['rules'])):
            for _ in range(12):
                x=rng.randrange(1<<t['n']);assert apply(t,apply(t,x,j),j)==x;checks['involution_samples']+=1
        # Reverse candidate rows on the actual rules against every column for selected obligations.
        st=Engine(t);D=list(dictionary(t))
        for m in p[:3]:
            for j,q in sorted(st.signature(m))[:2]:
                actual,_,_=reverse_features(t,st.F,j,q)
                expected={u for u in D if q in (subst_m(u,st.F[j])^{u})}
                assert actual==expected;checks['frozen_reverse_rows_exact']+=1
        for a in ('A','B','C','D','E'):
            row=run_one(t,a,13,pr,Toy('repeat'))
            if a in ('C','D','E'):assert not row['duplicates']
            if control:assert row['status']=='unknown'
            if row['certificate']:assert verify(t,row['certificate'])
            checks['mock_runs']+=1
    # Reproduce full frozen schedule from logged mock logits and detect corruption.
    ts={t['id']:t for t in pr['tasks']};rows=[normalize(run_one(ts[s['task']],s['arm'],s['seed'],pr,Toy('neutral'))) for s in pr['schedule']]
    validate_saved(rows,pr);checks['replayed_mock_runs']=len(rows)
    bad=json.loads(json.dumps(rows));bad[0]['proposals'][0]^=1
    try:validate_saved(bad,pr)
    except RuntimeError:checks['tamper_rejections']+=1
    else:raise AssertionError('Corrupted trace accepted')
    # Standalone V4 witness-stop regression, without changing any original results.
    for t in json.loads((ROOT/'v4_regression.json').read_text()):
        v=solve(t);assert v['status']==('possible' if direct(t)['solutions'] else 'impossible');checks['v4_closure_regressions']+=1
        if v['status']=='possible':assert verify_witness(t,v['witness'])
        if t['id']=='J4':
            st=State(t)
            for a in (3,4,5):st.step(a)
            assert st.verdict()['status']=='unknown' and witness_stop(st)['status']=='possible';checks['v4_early_witness_regression']+=1
    # Test native adapter API contract without GPU: deterministic mock logits depend on entire evaluated context.
    class FakeLlama:
        def __init__(self,**kw):self.tokens=[]
        def tokenize(self,b,**kw):return list(b)
        def detokenize(self,z):return bytes(z)
        def reset(self):self.tokens=[]
        def eval(self,ids):self.tokens.extend(ids)
        @property
        def ctx(self):return self
    def logits(ctx,i):return [((sum(ctx.tokens)+j*17+len(ctx.tokens)*3)%97)/17 for j in range(256)]
    old=sys.modules.get('llama_cpp');sys.modules['llama_cpp']=types.SimpleNamespace(Llama=FakeLlama,llama_supports_gpu_offload=lambda:True,llama_get_logits_ith=logits,__version__='mock')
    try:
        model=Local('mock',-1,False);assert backend_check(model,pr)==0
        for t in (pr['tasks'][0],pr['tasks'][-1]):
            model.fresh=False;r=run_one(t,'E',42,pr,model)
            model.fresh=True;q=run_one(t,'E',42,pr,model)
            assert r['trace']==q['trace'] and r['events']==q['events'];checks['mock_cache_equivalence']+=1
    finally:
        if old is None:sys.modules.pop('llama_cpp',None)
        else:sys.modules['llama_cpp']=old
    print(json.dumps(dict(checks),indent=2));print('SELFTEST PASSED')
    return dict(checks)
if __name__=='__main__':test()
